#!/usr/bin/env python3
"""
Simple Auto-Processor for the Personal AI Employee system.
Processes files directly and creates all required folders.
"""

import time
import os
from pathlib import Path
import shutil
import sys
import logging

# Add the project root to the path
sys.path.append(str(Path(__file__).parent))

from processors.plan_generator import plan_generator
from processors.approval_processor import approval_processor

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def ensure_vault_structure():
    """Ensure all required vault folders exist."""
    vault_path = Path("./vault")
    folders = ["Needs_Action", "Done", "Approval_Queue", "Plans", "Inbox"]

    for folder in folders:
        (vault_path / folder).mkdir(parents=True, exist_ok=True)
        logger.info(f"Ensured folder exists: {vault_path / folder}")

    return vault_path

def process_needs_action_files():
    """Process all files in the Needs_Action folder."""
    vault_path = ensure_vault_structure()
    needs_action_dir = vault_path / "Needs_Action"

    if not needs_action_dir.exists():
        logger.warning("Needs_Action directory does not exist")
        return

    # Get all markdown files in Needs_Action
    action_files = list(needs_action_dir.glob("*.md"))

    if not action_files:
        logger.info("No files to process in Needs_Action")
        return

    logger.info(f"Processing {len(action_files)} file(s) from Needs_Action...")

    for action_file in action_files:
        logger.info(f"Processing: {action_file.name}")

        # Read the file content to determine what to do
        with open(action_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Check if the file needs approval first
        if approval_processor.check_needs_approval(action_file):
            logger.info(f"  - Requires approval, moving to Approval_Queue")

            # Create approval request
            approval_request = approval_processor.create_approval_request(
                action_file,
                'Auto-detected sensitive content requiring approval'
            )

            if approval_request:
                logger.info(f"  - Created approval request: {approval_request.name}")

                # Move the original file to Done since it's now in approval queue
                done_dir = vault_path / "Done"
                new_done_path = done_dir / action_file.name
                shutil.move(str(action_file), str(new_done_path))
                logger.info(f"  - Moved original file to Done: {action_file.name}")
            else:
                # If approval request creation failed, move to Done
                done_dir = vault_path / "Done"
                new_done_path = done_dir / action_file.name
                shutil.move(str(action_file), str(new_done_path))
                logger.info(f"  - Approval failed, moved to Done: {action_file.name}")

        else:
            # Check if it's a complex task that needs planning
            if plan_generator._requires_detailed_planning(content):
                logger.info(f"  - Complex task detected, generating plan")

                # Generate plan from the action file
                plan_result = plan_generator.generate_plan_from_action_file(action_file)

                if plan_result:
                    logger.info(f"  - Plan generated: {plan_result.name}")

                    # Move the original file to Done after plan generation
                    done_dir = vault_path / "Done"
                    new_done_path = done_dir / action_file.name
                    shutil.move(str(action_file), str(new_done_path))
                    logger.info(f"  - Moved original file to Done: {action_file.name}")
                else:
                    # If plan generation failed, move to Done anyway
                    done_dir = vault_path / "Done"
                    new_done_path = done_dir / action_file.name
                    shutil.move(str(action_file), str(new_done_path))
                    logger.info(f"  - No plan needed, moved to Done: {action_file.name}")
            else:
                # Simple task, just move to Done
                done_dir = vault_path / "Done"
                new_done_path = done_dir / action_file.name
                shutil.move(str(action_file), str(new_done_path))
                logger.info(f"  - Simple task, moved to Done: {action_file.name}")

    logger.info(f"Finished processing {len(action_files)} file(s)")

def main():
    """Main function to process files once."""
    logger.info("Starting Simple Auto-Processor for Personal AI Employee system...")

    # Ensure vault structure exists
    ensure_vault_structure()

    # Process all current files in Needs_Action
    process_needs_action_files()

    # Show summary
    vault_path = Path("./vault")
    for folder in ["Needs_Action", "Done", "Approval_Queue", "Plans"]:
        folder_path = vault_path / folder
        if folder_path.exists():
            files = list(folder_path.glob("*.md"))
            logger.info(f"{folder}: {len(files)} files")

    logger.info("Simple Auto-Processor completed.")

if __name__ == "__main__":
    main()