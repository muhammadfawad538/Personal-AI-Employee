"""
File system watcher for the Personal AI Employee (Digital FTE) project.

This watcher monitors a specified directory for new files and creates
action files in the /Needs_Action folder when new files are detected.
"""

import time
import logging
from pathlib import Path
from datetime import datetime
import hashlib
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Add the parent directory to the path so we can import the base watcher
import sys
sys.path.append(str(Path(__file__).parent.parent))

from watchers.base_watcher import BaseWatcher
from scripts.utils import write_file_with_frontmatter


class DropFolderHandler(FileSystemEventHandler):
    """
    Event handler for file system events in the monitored folder.
    """
    def __init__(self, watcher_instance):
        self.watcher = watcher_instance
        super().__init__()

    def on_created(self, event):
        if not event.is_directory:
            self.watcher.handle_new_file(Path(event.src_path))

    def on_modified(self, event):
        if not event.is_directory:
            # Only process if it's a new file we haven't seen before
            if str(event.src_path) not in self.watcher.processed_files:
                self.watcher.handle_new_file(Path(event.src_path))


class FileSystemWatcher(BaseWatcher):
    """
    File system watcher implementation that monitors a directory for new files.
    """

    def __init__(
        self,
        vault_path: str,
        monitored_folder: str,
        check_interval: int = 30  # Check every 30 seconds
    ):
        """
        Initialize the file system watcher.

        Args:
            vault_path: Path to the Obsidian vault directory
            monitored_folder: Path to the folder to monitor for new files
            check_interval: Time in seconds between checks for new files
        """
        super().__init__(vault_path, check_interval)
        self.monitored_folder = Path(monitored_folder)

        # Ensure the monitored folder exists
        if not self.monitored_folder.exists():
            self.logger.warning(f"Monitored folder does not exist: {self.monitored_folder}")
            self.monitored_folder.mkdir(parents=True, exist_ok=True)

        # Keep track of files we've already seen
        self.processed_files = set()
        self.new_files_queue = []

        # Set up the watchdog observer
        self.observer = Observer()
        self.event_handler = DropFolderHandler(self)
        self.observer.schedule(self.event_handler, str(self.monitored_folder), recursive=False)

        # Scan the folder initially to avoid processing existing files
        self._scan_initial_files()

        self.logger.info(f"FileSystemWatcher initialized - monitoring: {self.monitored_folder}")

    def _scan_initial_files(self):
        """Scan the monitored folder initially to avoid processing existing files."""
        if self.monitored_folder.exists():
            for file_path in self.monitored_folder.iterdir():
                if file_path.is_file():
                    self.processed_files.add(str(file_path.resolve()))

    def handle_new_file(self, file_path: Path):
        """Handle a new file detected by the watchdog."""
        file_key = str(file_path.resolve())

        # Check if this is a new file we haven't seen before
        if file_key not in self.processed_files:
            self.new_files_queue.append(file_path)
            self.processed_files.add(file_key)
            self.logger.info(f"New file detected: {file_path}")

    def check_for_updates(self) -> list:
        """
        Check for new files in the monitored folder.

        Returns:
            List of new file paths to process
        """
        # Get all queued new files and clear the queue
        new_files = self.new_files_queue[:]
        self.new_files_queue.clear()
        return new_files

    def create_action_file(self, file_path: Path) -> Path:
        """
        Create an action file in the Needs_Action folder for the detected file.

        Args:
            file_path: Path to the new file that was detected

        Returns:
            Path to the created action file
        """
        # Generate a unique filename based on the original file and timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        original_name = file_path.name
        file_hash = hashlib.md5(str(file_path).encode()).hexdigest()[:8]

        # Create the action file name
        action_filename = f"FILE_{file_hash}_{timestamp}_{original_name}.md"
        action_filepath = self.needs_action / action_filename

        # Create frontmatter with file information
        frontmatter = {
            'type': 'file_drop',
            'original_name': original_name,
            'size': file_path.stat().st_size,
            'path': str(file_path.absolute()),
            'created': datetime.now().isoformat(),
            'status': 'pending',
            'priority': 'medium'
        }

        # Create content for the action file
        content = f"""New file detected in monitored folder.

## File Details
- Original Name: {original_name}
- Size: {file_path.stat().st_size} bytes
- Path: {file_path.absolute()}
- Detected: {datetime.now().isoformat()}

## Recommended Actions
- [ ] Review file content
- [ ] Determine appropriate processing
- [ ] Take required action
- [ ] Move to /Done when complete
"""

        # Write the action file with frontmatter
        write_file_with_frontmatter(action_filepath, frontmatter, content)

        # Update dashboard metrics
        self._update_dashboard_metrics()

        return action_filepath

    def _update_dashboard_metrics(self):
        """Update dashboard metrics after creating an action file."""
        dashboard_path = self.vault_path / "Dashboard.md"
        if dashboard_path.exists():
            # Count active tasks in Needs_Action folder
            active_tasks = len(list(self.needs_action.glob("*.md")))

            # Import the update function from utils
            from scripts.utils import update_dashboard_metrics
            update_dashboard_metrics(dashboard_path, active_tasks=active_tasks)

    def run(self):
        """
        Main run loop for the watcher using watchdog observer.

        Overrides the base class run method to use the watchdog observer.
        """
        self.logger.info(f'Starting {self.__class__.__name__}')

        # Start the observer
        self.observer.start()
        self.logger.info(f'Observer started, monitoring: {self.monitored_folder}')

        try:
            while True:
                # Check for updates and create action files as needed
                items = self.check_for_updates()
                for item in items:
                    action_file = self.create_action_file(item)
                    self.logger.info(f'Created action file: {action_file}')

                # Sleep for the check interval
                time.sleep(self.check_interval)
        except KeyboardInterrupt:
            self.logger.info("Stopping observer...")
            self.observer.stop()
        finally:
            self.observer.join()


def main():
    """Command line interface for the file system watcher."""
    import argparse

    parser = argparse.ArgumentParser(description='File System Watcher for AI Employee')
    parser.add_argument(
        '--vault-path',
        type=str,
        default='./vault',
        help='Path to the Obsidian vault directory'
    )
    parser.add_argument(
        '--monitored-folder',
        type=str,
        required=True,
        help='Path to the folder to monitor for new files'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=30,
        help='Interval in seconds between checks (default: 30)'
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

    # Create and start the watcher
    watcher = FileSystemWatcher(
        vault_path=args.vault_path,
        monitored_folder=args.monitored_folder,
        check_interval=args.interval
    )

    try:
        watcher.run()
    except KeyboardInterrupt:
        print("\nFile system watcher stopped by user.")
    except Exception as e:
        logging.error(f"Error in file system watcher: {e}")


if __name__ == "__main__":
    main()