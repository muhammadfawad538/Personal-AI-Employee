"""
Orchestrator script for running watchers in the Personal AI Employee (Digital FTE) project.

This script provides a centralized way to run and manage different watcher processes.
"""

import sys
import argparse
import logging
from pathlib import Path
import threading
import time

# Add the parent directory to the path so we can import watcher modules
sys.path.append(str(Path(__file__).parent.parent))

from watchers.filesystem_watcher import FileSystemWatcher
from watchers.gmail_watcher import GmailWatcher
from watchers.whatsapp_watcher import WhatsAppWatcher


def run_filesystem_watcher(vault_path, monitored_folder, interval):
    """
    Run the file system watcher.

    Args:
        vault_path: Path to the Obsidian vault
        monitored_folder: Path to the folder to monitor
        interval: Check interval in seconds
    """
    watcher = FileSystemWatcher(
        vault_path=vault_path,
        monitored_folder=monitored_folder,
        check_interval=interval
    )

    try:
        watcher.run()
    except KeyboardInterrupt:
        print("\nFile system watcher stopped by user.")
    except Exception as e:
        logging.error(f"Error in file system watcher: {e}")


def run_gmail_watcher(vault_path, credentials_file, token_file, label_filter, interval):
    """
    Run the Gmail watcher.

    Args:
        vault_path: Path to the Obsidian vault
        credentials_file: Path to Google API credentials file
        token_file: Path to saved authentication token
        label_filter: Gmail label to filter by
        interval: Check interval in seconds
    """
    watcher = GmailWatcher(
        vault_path=vault_path,
        credentials_file=credentials_file,
        token_file=token_file,
        check_interval=interval,
        label_filter=label_filter
    )

    if not watcher.service:
        print("Error: Unable to authenticate with Gmail. Please check your credentials.")
        return

    try:
        watcher.run()
    except KeyboardInterrupt:
        print("\nGmail watcher stopped by user.")
    except Exception as e:
        logging.error(f"Error in Gmail watcher: {e}")


def run_whatsapp_watcher(vault_path, api_url, api_token, phone_number_id, webhook_verify_token, interval):
    """
    Run the WhatsApp watcher.

    Args:
        vault_path: Path to the Obsidian vault
        api_url: WhatsApp Business API URL
        api_token: Access token for the API
        phone_number_id: WhatsApp Business phone number ID
        webhook_verify_token: Token for webhook verification
        interval: Check interval in seconds
    """
    watcher = WhatsAppWatcher(
        vault_path=vault_path,
        api_url=api_url,
        api_token=api_token,
        phone_number_id=phone_number_id,
        check_interval=interval,
        webhook_verify_token=webhook_verify_token
    )

    try:
        watcher.run()
    except KeyboardInterrupt:
        print("\nWhatsApp watcher stopped by user.")
    except Exception as e:
        logging.error(f"Error in WhatsApp watcher: {e}")


def run_multi_channel_watchers(watchers_config):
    """
    Run multiple watchers simultaneously based on configuration.

    Args:
        watchers_config: List of watcher configurations
    """
    threads = []

    for config in watchers_config:
        watcher_type = config['type']
        vault_path = config.get('vault_path', './vault')

        if watcher_type == 'filesystem':
            thread = threading.Thread(
                target=run_filesystem_watcher,
                args=(vault_path, config['monitored_folder'], config.get('interval', 30))
            )
        elif watcher_type == 'gmail':
            thread = threading.Thread(
                target=run_gmail_watcher,
                args=(
                    vault_path,
                    config.get('credentials_file', 'credentials.json'),
                    config.get('token_file', 'token.pickle'),
                    config.get('label_filter', 'UNREAD'),
                    config.get('interval', 60)
                )
            )
        elif watcher_type == 'whatsapp':
            thread = threading.Thread(
                target=run_whatsapp_watcher,
                args=(
                    vault_path,
                    config['api_url'],
                    config['api_token'],
                    config['phone_number_id'],
                    config.get('webhook_verify_token'),
                    config.get('interval', 30)
                )
            )
        else:
            print(f"Unknown watcher type: {watcher_type}")
            continue

        thread.daemon = True
        threads.append(thread)
        thread.start()
        print(f"Started {watcher_type} watcher in thread")

    # Keep the main thread alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nMulti-channel watchers stopped by user.")


def main():
    parser = argparse.ArgumentParser(description='Watcher Orchestrator for AI Employee')
    parser.add_argument(
        '--watcher-type',
        type=str,
        required=False,  # Made optional to support multi-channel
        choices=['filesystem', 'gmail', 'whatsapp'],
        help='Type of watcher to run: filesystem, gmail, or whatsapp'
    )
    parser.add_argument(
        '--vault-path',
        type=str,
        default='./vault',
        help='Path to the Obsidian vault directory'
    )
    parser.add_argument(
        '--monitored-folder',
        type=str,
        help='Path to the folder to monitor (required for filesystem watcher)'
    )
    parser.add_argument(
        '--credentials-file',
        type=str,
        default='credentials.json',
        help='Path to Google API credentials file (for Gmail watcher)'
    )
    parser.add_argument(
        '--token-file',
        type=str,
        default='token.pickle',
        help='Path to save/load authentication token (for Gmail watcher)'
    )
    parser.add_argument(
        '--label-filter',
        type=str,
        default='UNREAD',
        help='Gmail label to filter by (for Gmail watcher)'
    )
    parser.add_argument(
        '--api-url',
        type=str,
        help='WhatsApp Business API URL (for WhatsApp watcher)'
    )
    parser.add_argument(
        '--api-token',
        type=str,
        help='WhatsApp Business API access token (for WhatsApp watcher)'
    )
    parser.add_argument(
        '--phone-number-id',
        type=str,
        help='WhatsApp Business phone number ID (for WhatsApp watcher)'
    )
    parser.add_argument(
        '--webhook-verify-token',
        type=str,
        help='Webhook verification token (for WhatsApp watcher)'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=30,
        help='Interval in seconds between checks (default: 30)'
    )
    parser.add_argument(
        '--multi-config',
        type=str,
        help='Path to multi-channel configuration file (JSON format)'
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

    # Check if multi-channel configuration is provided
    if args.multi_config:
        import json
        with open(args.multi_config, 'r') as f:
            config = json.load(f)
        run_multi_channel_watchers(config.get('watchers', []))
    elif args.watcher_type == 'filesystem':
        if not args.monitored_folder:
            print("Error: --monitored-folder is required for filesystem watcher")
            sys.exit(1)

        run_filesystem_watcher(
            vault_path=args.vault_path,
            monitored_folder=args.monitored_folder,
            interval=args.interval
        )
    elif args.watcher_type == 'gmail':
        run_gmail_watcher(
            vault_path=args.vault_path,
            credentials_file=args.credentials_file,
            token_file=args.token_file,
            label_filter=args.label_filter,
            interval=args.interval
        )
    elif args.watcher_type == 'whatsapp':
        if not args.api_url or not args.api_token or not args.phone_number_id:
            print("Error: --api-url, --api-token, and --phone-number-id are required for WhatsApp watcher")
            sys.exit(1)

        run_whatsapp_watcher(
            vault_path=args.vault_path,
            api_url=args.api_url,
            api_token=args.api_token,
            phone_number_id=args.phone_number_id,
            webhook_verify_token=args.webhook_verify_token,
            interval=args.interval
        )
    else:
        # If no specific watcher type is specified, show help
        parser.print_help()


if __name__ == "__main__":
    main()