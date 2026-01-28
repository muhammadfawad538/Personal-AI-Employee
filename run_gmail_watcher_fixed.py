#!/usr/bin/env python3
"""
Script to run the Gmail watcher for the Personal AI Employee (Digital FTE) project.
"""

import argparse
import logging
import sys
from pathlib import Path
import os

# Add the parent directory to the path so we can import the gmail watcher
sys.path.append(str(Path(__file__).parent))

def main():
    parser = argparse.ArgumentParser(description='Gmail Watcher for AI Employee')
    parser.add_argument(
        '--vault-path',
        type=str,
        default='./vault',
        help='Path to the Obsidian vault directory'
    )
    parser.add_argument(
        '--credentials-file',
        type=str,
        default='credentials.json',
        help='Path to Google API credentials file'
    )
    parser.add_argument(
        '--token-file',
        type=str,
        default='token.pickle',
        help='Path to save/load authentication token'
    )
    parser.add_argument(
        '--label-filter',
        type=str,
        default='UNREAD',
        help='Gmail label to filter by (e.g., UNREAD, INBOX, CATEGORY_UPDATES)'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=60,
        help='Interval in seconds between checks (default: 60)'
    )
    parser.add_argument(
        '--auth-method',
        type=str,
        choices=['local', 'console'],
        default='local',
        help='Authentication method: local (opens browser) or console (prints URL)'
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

    # Import the Gmail watcher
    from watchers.gmail_watcher import GmailWatcher

    # Temporarily set auth method in the GmailWatcher
    # We'll modify the authenticate method to accept the auth method as parameter
    watcher = GmailWatcher(
        vault_path=args.vault_path,
        credentials_file=args.credentials_file,
        token_file=args.token_file,
        check_interval=args.interval,
        label_filter=args.label_filter
    )

    if not watcher.service:
        print("Error: Unable to authenticate with Gmail. Please check your credentials.")
        print("Make sure you have:")
        print("1. Created a Google Cloud project with Gmail API enabled")
        print("2. Downloaded credentials.json from Google Cloud Console")
        print("3. Set up credentials for a 'Desktop application' (not web application)")
        print("4. Installed required dependencies: pip install google-api-python-client google-auth google-auth-oauthlib google-auth-httplib2")
        return

    try:
        print("Starting Gmail watcher... Press Ctrl+C to stop.")
        watcher.run()
    except KeyboardInterrupt:
        print("\nGmail watcher stopped by user.")
    except Exception as e:
        logging.error(f"Error in Gmail watcher: {e}")

if __name__ == "__main__":
    main()