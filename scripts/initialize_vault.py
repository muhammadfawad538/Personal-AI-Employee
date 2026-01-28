"""
Vault initialization script for the Personal AI Employee (Digital FTE) project.

This script creates the complete vault structure with all required files and folders
according to the Bronze tier specification.
"""

import os
import sys
from pathlib import Path
import argparse
import logging
from datetime import datetime

# Add the scripts directory to the path so we can import utils
sys.path.append(str(Path(__file__).parent))

from utils import ensure_directory_exists, write_file_with_frontmatter


def initialize_vault(vault_path: Path = None, force: bool = False):
    """
    Initialize the complete vault structure.

    Args:
        vault_path: Path to the vault directory (defaults to ./vault)
        force: Whether to overwrite existing files
    """
    if vault_path is None:
        vault_path = Path('./vault')

    logger = logging.getLogger(__name__)
    logger.info(f"Initializing vault at: {vault_path}")

    # Ensure main vault directory exists
    if not ensure_directory_exists(vault_path):
        logger.error(f"Failed to create vault directory: {vault_path}")
        return False

    # Create folder structure
    folders = [
        vault_path / 'Inbox',
        vault_path / 'Needs_Action',
        vault_path / 'Done'
    ]

    for folder in folders:
        if not ensure_directory_exists(folder):
            logger.error(f"Failed to create folder: {folder}")
            return False
        logger.info(f"Created folder: {folder}")

    # Create Dashboard.md if it doesn't exist or force is True
    dashboard_path = vault_path / 'Dashboard.md'
    if not dashboard_path.exists() or force:
        dashboard_content = f"""# Dashboard

Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Active Tasks
- 0 items in /Needs_Action

## Today's Activity
- 0 items completed
- 0 errors reported

## Recent Activity
- [{datetime.now().strftime('%Y-%m-%d %H:%M')}] Vault initialized successfully
- [{datetime.now().strftime('%Y-%m-%d %H:%M')}] System ready for processing

## System Status
- Watchers: Not running
- Last processed: Never
- Connected services: None
"""

        if dashboard_path.exists() and not force:
            logger.warning(f"Dashboard.md already exists at {dashboard_path}, skipping creation (use --force to overwrite)")
        else:
            try:
                with open(dashboard_path, 'w', encoding='utf-8') as f:
                    f.write(dashboard_content)
                logger.info(f"Created Dashboard.md at {dashboard_path}")
            except Exception as e:
                logger.error(f"Failed to create Dashboard.md: {e}")
                return False
    else:
        logger.info(f"Dashboard.md already exists at {dashboard_path}, skipping creation")

    # Create Company_Handbook.md if it doesn't exist or force is True
    handbook_path = vault_path / 'Company_Handbook.md'
    if not handbook_path.exists() or force:
        handbook_content = f"""# Company Handbook

Last Updated: {datetime.now().strftime('%Y-%m-%d')}

## Rules of Engagement

### Communication Guidelines
- Always be professional and courteous in all interactions
- Respond to urgent matters within 24 hours
- Escalate sensitive or complex issues to human supervisor

### Approval Thresholds
- All payments over $100 require human approval
- New vendor relationships require human approval
- Contract negotiations require human approval
- Legal matters require human approval

### Business Priorities
- Customer satisfaction is the top priority
- Maintain accurate records of all business activities
- Follow up on outstanding tasks regularly
- Proactively identify potential issues

### Contact Information
- Primary contact: [Your Name]
- Emergency contact: [Emergency Contact Info]
- Preferred communication: [Email/Phone/Other]

### Data Handling
- Never share sensitive information without approval
- Maintain confidentiality of all business dealings
- Securely store all documents and communications
- Follow data retention policies

## Daily Operations

### Morning Routine
- Check Dashboard for overnight activities
- Review pending tasks from /Needs_Action
- Prioritize tasks based on urgency and importance

### End-of-Day Checklist
- Move completed tasks to /Done
- Update Dashboard with daily metrics
- Flag any issues requiring human attention
- Prepare summary for next day's activities

## Ethics and Responsibility
- Always act in the best interest of the business
- Maintain integrity in all business dealings
- Respect privacy and confidentiality
- Follow all applicable laws and regulations
"""

        if handbook_path.exists() and not force:
            logger.warning(f"Company_Handbook.md already exists at {handbook_path}, skipping creation (use --force to overwrite)")
        else:
            try:
                with open(handbook_path, 'w', encoding='utf-8') as f:
                    f.write(handbook_content)
                logger.info(f"Created Company_Handbook.md at {handbook_path}")
            except Exception as e:
                logger.error(f"Failed to create Company_Handbook.md: {e}")
                return False
    else:
        logger.info(f"Company_Handbook.md already exists at {handbook_path}, skipping creation")

    logger.info(f"Vault initialization completed successfully at: {vault_path}")
    return True


def main():
    parser = argparse.ArgumentParser(description='Initialize the AI Employee vault structure')
    parser.add_argument(
        '--vault-path',
        type=str,
        default='./vault',
        help='Path to the vault directory (default: ./vault)'
    )
    parser.add_argument(
        '--force',
        action='store_true',
        help='Overwrite existing files'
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

    logger = logging.getLogger(__name__)
    logger.info("Starting vault initialization...")

    success = initialize_vault(Path(args.vault_path), args.force)

    if success:
        logger.info("Vault initialization completed successfully!")
        print(f"Vault initialized at: {args.vault_path}")
        print("Folders created: Inbox, Needs_Action, Done")
        print("Files created: Dashboard.md, Company_Handbook.md")
    else:
        logger.error("Vault initialization failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()