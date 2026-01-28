#!/usr/bin/env python3
"""
Enhanced File System Watcher with Auto-Processing for the Personal AI Employee system.
Monitors the watched_files folder and automatically processes files based on content.
"""

import time
import logging
from pathlib import Path
from datetime import datetime
import hashlib
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import shutil
from processors.plan_generator import plan_generator
from processors.approval_processor import approval_processor

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class EnhancedFileHandler(FileSystemEventHandler):
    """Enhanced file system event handler that processes files automatically."""

    def __init__(self, vault_path, watched_folder):
        self.vault_path = Path(vault_path)
        self.watched_folder = Path(watched_folder)

        # Create vault subdirectories if they don't exist
        (self.vault_path / "Needs_Action").mkdir(parents=True, exist_ok=True)
        (self.vault_path / "Done").mkdir(parents=True, exist_ok=True)
        (self.vault_path / "Approval_Queue").mkdir(parents=True, exist_ok=True)
        (self.vault_path / "Plans").mkdir(parents=True, exist_ok=True)

        # Track processed files to avoid duplicates
        self.processed_files = set()
        self.processing_lock = set()  # Track files currently being processed

        # Initially scan for existing files to avoid processing them
        self._scan_initial_files()

        logger.info(f"EnhancedFileHandler initialized - monitoring: {self.watched_folder}")

    def _scan_initial_files(self):
        """Scan the watched folder initially to avoid processing existing files."""
        if self.watched_folder.exists():
            for file_path in self.watched_folder.iterdir():
                if file_path.is_file():
                    self.processed_files.add(str(file_path.resolve()))

    def on_created(self, event):
        if not event.is_directory:
            file_path = Path(event.src_path)
            file_key = str(file_path.resolve())

            # Only process if not already processed, currently processing, or already marked as PROCESSED
            if (file_key not in self.processed_files and
                file_key not in self.processing_lock and
                not self._is_processed_file(file_path)):
                self._handle_new_file(file_path)

    def on_modified(self, event):
        if not event.is_directory:
            file_path = Path(event.src_path)
            file_key = str(file_path.resolve())

            # Only process if not already processed, currently processing, or already marked as PROCESSED
            if (file_key not in self.processed_files and
                file_key not in self.processing_lock and
                not self._is_processed_file(file_path)):
                self._handle_new_file(file_path)

    def _is_processed_file(self, file_path):
        """Check if a file is already a processed file (starts with PROCESSED_)"""
        return file_path.name.startswith("PROCESSED_")

    def _handle_new_file(self, file_path):
        """Handle a new file by creating appropriate action files."""
        file_key = str(file_path.resolve())

        # Add to processing lock to prevent duplicate processing
        self.processing_lock.add(file_key)
        logger.info(f"New file detected: {file_path.name}")

        try:
            # Check if the original file still exists before processing
            if not file_path.exists():
                logger.warning(f"Original file no longer exists: {file_path.name}")
                return

            # Read the file content
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            except UnicodeDecodeError:
                # If it's not a text file, read as binary and convert to text
                with open(file_path, 'rb') as f:
                    content = str(f.read())

            # Create a markdown file in Needs_Action with the original content
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            original_name = file_path.stem
            file_hash = hashlib.md5(str(file_path).encode()).hexdigest()[:8]

            # Create the action file name
            action_filename = f"FILE_{file_hash}_{timestamp}_{original_name[:50]}.md"
            action_filepath = self.vault_path / "Needs_Action" / action_filename

            # Create content for the action file
            action_content = f"""# Action Required: {original_name}

## Original File Details
- Original Name: {file_path.name}
- Size: {file_path.stat().st_size} bytes
- Path: {file_path.absolute()}
- Detected: {datetime.now().isoformat()}

## File Content
{content}

## Auto-Analysis
- File type: {self._determine_file_type(file_path)}
- Content length: {len(content)} characters
"""

            # Write the action file
            with open(action_filepath, 'w', encoding='utf-8') as f:
                f.write(action_content)

            logger.info(f"Created action file: {action_filepath.name}")

            # Process the action file immediately
            self._process_action_file(action_filepath, file_path)

        except Exception as e:
            logger.error(f"Error processing file {file_path.name}: {e}")
        finally:
            # Remove from processing lock and add to processed files
            self.processing_lock.discard(file_key)
            self.processed_files.add(file_key)

    def _determine_file_type(self, file_path):
        """Determine the type of file based on extension."""
        ext = file_path.suffix.lower()
        if ext in ['.txt', '.md', '.csv']:
            return "text"
        elif ext in ['.jpg', '.png', '.gif', '.bmp']:
            return "image"
        elif ext in ['.pdf', '.doc', '.docx']:
            return "document"
        else:
            return "other"

    def _process_action_file(self, action_file_path, original_file_path):
        """Process the action file and move it to appropriate folder based on content."""

        # Read the action file content
        with open(action_file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Check if the content requires approval
        if approval_processor.check_needs_approval(action_file_path):
            logger.info(f"Action file {action_file_path.name} requires approval")

            # Create approval request
            approval_request = approval_processor.create_approval_request(
                action_file_path,
                'Auto-detected sensitive content requiring approval'
            )

            if approval_request:
                logger.info(f"Created approval request: {approval_request.name}")

                # Move original file to watched_files as processed (only if it still exists)
                processed_path = self.watched_folder / f"PROCESSED_{original_file_path.name}"
                if original_file_path.exists():
                    try:
                        original_file_path.rename(processed_path)
                    except OSError as e:
                        logger.error(f"Could not rename original file: {e}")

                # Also remove the action file from Needs_Action
                if action_file_path.exists():
                    try:
                        action_file_path.unlink()
                    except OSError as e:
                        logger.error(f"Could not remove action file: {e}")
            else:
                # If approval request creation failed, move to Done
                done_path = self.vault_path / "Done" / action_file_path.name
                if action_file_path.exists():
                    try:
                        action_file_path.rename(done_path)
                    except OSError as e:
                        logger.error(f"Could not move action file to Done: {e}")
                logger.info(f"Moved to Done: {action_file_path.name}")

        # Check if the content is complex and needs planning
        elif plan_generator._requires_detailed_planning(content):
            logger.info(f"Complex task detected in {action_file_path.name}, generating plan")

            # Generate plan from the action file
            plan_result = plan_generator.generate_plan_from_action_file(action_file_path)

            if plan_result:
                logger.info(f"Plan generated: {plan_result.name}")

                # Move original file to watched_files as processed (only if it still exists)
                processed_path = self.watched_folder / f"PROCESSED_{original_file_path.name}"
                if original_file_path.exists():
                    try:
                        original_file_path.rename(processed_path)
                    except OSError as e:
                        logger.error(f"Could not rename original file: {e}")

                # Also remove the action file from Needs_Action
                if action_file_path.exists():
                    try:
                        action_file_path.unlink()
                    except OSError as e:
                        logger.error(f"Could not remove action file: {e}")
            else:
                # If plan generation failed, move to Done
                done_path = self.vault_path / "Done" / action_file_path.name
                if action_file_path.exists():
                    try:
                        action_file_path.rename(done_path)
                    except OSError as e:
                        logger.error(f"Could not move action file to Done: {e}")
                logger.info(f"Moved to Done: {action_file_path.name}")

        else:
            # Simple task - move to Done
            done_path = self.vault_path / "Done" / action_file_path.name
            if action_file_path.exists():
                try:
                    action_file_path.rename(done_path)
                except OSError as e:
                    logger.error(f"Could not move action file to Done: {e}")
            logger.info(f"Simple task, moved to Done: {action_file_path.name}")

            # Move original file to watched_files as processed (only if it still exists)
            processed_path = self.watched_folder / f"PROCESSED_{original_file_path.name}"
            if original_file_path.exists():
                try:
                    original_file_path.rename(processed_path)
                except OSError as e:
                    logger.error(f"Could not rename original file: {e}")

def main():
    """Main function to run the enhanced watcher."""
    import argparse

    parser = argparse.ArgumentParser(description='Enhanced File System Watcher with Auto-Processing')
    parser.add_argument(
        '--vault-path',
        type=str,
        default='./vault',
        help='Path to the Obsidian vault directory'
    )
    parser.add_argument(
        '--watched-folder',
        type=str,
        required=True,
        help='Path to the folder to monitor for new files'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )

    args = parser.parse_args()

    # Set up logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
    )

    # Create the event handler
    event_handler = EnhancedFileHandler(args.vault_path, args.watched_folder)

    # Create the observer
    observer = Observer()
    observer.schedule(event_handler, str(Path(args.watched_folder)), recursive=False)

    # Start the observer
    observer.start()
    logger.info(f'Enhanced File System Watcher started, monitoring: {args.watched_folder}')
    logger.info(f'Vault path: {args.vault_path}')
    logger.info('Press Ctrl+C to stop the watcher...')

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Stopping watcher...")
        observer.stop()

    observer.join()
    logger.info("Enhanced File System Watcher stopped.")

if __name__ == "__main__":
    main()