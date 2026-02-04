#!/usr/bin/env python3
"""
Continuous Auto-Processor for the Personal AI Employee system.
Monitors the Needs_Action folder and processes files automatically.
"""

import time
import os
from pathlib import Path
import logging
import sys
import hashlib

# Add the project root to the path
sys.path.append(str(Path(__file__).parent))

from simple_auto_processor import process_needs_action_files

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    """Main loop that continuously monitors and processes Needs_Action files."""
    logger.info("Starting Continuous Auto-Processor for Personal AI Employee system...")
    logger.info("This will automatically process files from Needs_Action folder.")
    logger.info("Press Ctrl+C to stop.\n")

    # Track processed files to prevent duplicates
    processed_files = set()
    last_processed_count = 0

    try:
        while True:
            # Get current files in Needs_Action
            needs_action_dir = Path("vault/Needs_Action")
            if needs_action_dir.exists():
                current_files = list(needs_action_dir.glob("*.md"))

                # Check if there are new files to process
                if len(current_files) != last_processed_count:
                    logger.info(f"Processing {len(current_files)} file(s) from Needs_Action...")

                    # Process the files
                    process_needs_action_files()

                    # Update counter
                    last_processed_count = len(current_files)
                else:
                    # Only log periodically to reduce noise
                    logger.debug("No new files to process in Needs_Action")

            time.sleep(5)  # Check every 5 seconds
    except KeyboardInterrupt:
        logger.info("\nContinuous auto-processor stopped by user.")

if __name__ == "__main__":
    main()