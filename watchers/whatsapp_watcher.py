"""
WhatsApp watcher for the Personal AI Employee (Digital FTE) project.

This watcher monitors WhatsApp Business API for new messages and creates
action files in the /Needs_Action folder when messages are received.
"""

import time
import logging
from pathlib import Path
from datetime import datetime
import hashlib
import json
from typing import List, Dict, Any, Optional
import aiohttp
from urllib.parse import urlencode


# Add the parent directory to the path so we can import the base watcher
import sys
sys.path.append(str(Path(__file__).parent.parent))

from watchers.base_watcher import BaseWatcher
from scripts.utils import write_file_with_frontmatter


class WhatsAppWatcher(BaseWatcher):
    """
    WhatsApp watcher implementation that monitors WhatsApp Business API for new messages.
    """

    def __init__(
        self,
        vault_path: str,
        api_url: str,
        api_token: str,
        phone_number_id: str,
        check_interval: int = 30,  # Check every 30 seconds
        webhook_verify_token: str = None
    ):
        """
        Initialize the WhatsApp watcher.

        Args:
            vault_path: Path to the Obsidian vault directory
            api_url: WhatsApp Business API URL
            api_token: Access token for the API
            phone_number_id: WhatsApp Business phone number ID
            check_interval: Time in seconds between checks for new messages
            webhook_verify_token: Token for webhook verification (if using webhooks)
        """
        super().__init__(vault_path, check_interval, channel_type="whatsapp")

        self.api_url = api_url
        self.api_token = api_token
        self.phone_number_id = phone_number_id
        self.webhook_verify_token = webhook_verify_token

        # Headers for API requests
        self.headers = {
            'Authorization': f'Bearer {self.api_token}',
            'Content-Type': 'application/json'
        }

        # Track processed messages to avoid duplicates
        self.processed_messages = set()

        # Initially scan for existing messages to avoid processing them
        self._scan_initial_messages()

        self.logger.info(f"WhatsAppWatcher initialized - monitoring for messages on number ID: {self.phone_number_id}")

    def _scan_initial_messages(self):
        """
        Scan for existing messages initially to avoid processing them as new.
        """
        try:
            # Get recent messages from the API
            recent_messages = self._fetch_recent_messages()

            for msg in recent_messages:
                message_id = msg.get('id', '')
                if message_id:
                    self.processed_messages.add(message_id)

        except Exception as e:
            self.logger.error(f"Error scanning initial messages: {e}")

    def _fetch_recent_messages(self) -> List[Dict[str, Any]]:
        """
        Fetch recent messages from the WhatsApp Business API.

        Returns:
            List of message dictionaries
        """
        try:
            # This is a simplified approach - in a real implementation, you would
            # query the API for recent messages. Since WhatsApp Business API primarily
            # works via webhooks, this would typically be implemented differently.

            # For demonstration purposes, we'll simulate fetching recent messages
            # In a real implementation, you would use the API to get message history
            messages_endpoint = f"{self.api_url}/v1/messages"

            # For now, return an empty list as the actual implementation would
            # rely on webhook events for real-time message reception
            return []

        except Exception as e:
            self.logger.error(f"Error fetching recent messages: {e}")
            return []

    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Check for new messages via API polling (simplified approach).

        Returns:
            List of new message dictionaries to process
        """
        try:
            # In a real implementation, WhatsApp messages are typically received via webhooks
            # For this implementation, we'll simulate by checking for messages
            # that would have been received via webhook

            # For now, return empty list as messages would normally come through webhooks
            # This is a placeholder for the actual implementation
            return []

        except Exception as e:
            self.logger.error(f"Error checking for new WhatsApp messages: {e}")
            return []

    def create_action_file(self, message_data: Dict[str, Any]) -> Path:
        """
        Create an action file in the Needs_Action folder for the detected message.

        Args:
            message_data: Dictionary containing message information

        Returns:
            Path to the created action file
        """
        # Generate a unique filename based on the message and timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        sender = message_data.get('from', 'unknown')
        message_hash = hashlib.md5(json.dumps(message_data, sort_keys=True).encode()).hexdigest()[:8]

        # Create the action file name
        action_filename = f"WHATSAPP_{message_hash}_{timestamp}_from_{sender[:30]}.md".replace(' ', '_').replace('__', '_')
        action_filepath = self.needs_action / action_filename

        # Create frontmatter with message information
        frontmatter = {
            'type': 'whatsapp',
            'message_id': message_data.get('id', ''),
            'sender': message_data.get('from', ''),
            'received_time': datetime.now().isoformat(),
            'status': 'pending',
            'priority': message_data.get('priority', 'medium'),
            'channel': 'whatsapp'
        }

        # Extract message content
        message_body = self._extract_message_content(message_data)

        # Create content for the action file
        content = f"""New WhatsApp message received via WhatsApp watcher.

## Message Details
- **From**: {message_data.get('from', 'Unknown')}
- **Received**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Message ID**: {message_data.get('id', 'N/A')}

## Message Content
{message_body}

## Recommended Actions
- [ ] Review message content
- [ ] Determine appropriate response
- [ ] Take required action
- [ ] Move to /Done when complete
"""

        # Write the action file with frontmatter
        write_file_with_frontmatter(action_filepath, frontmatter, content)

        # Update dashboard metrics
        self._update_dashboard_metrics()

        self.logger.info(f"Created action file for WhatsApp message from: {message_data.get('from', 'unknown')}")
        return action_filepath

    def _extract_message_content(self, message_data: Dict[str, Any]) -> str:
        """
        Extract the content of a WhatsApp message.

        Args:
            message_data: Dictionary containing message data

        Returns:
            Message content as string
        """
        # WhatsApp messages can contain different types of content
        # This handles text messages primarily

        if 'messages' in message_data:
            for msg in message_data['messages']:
                if msg.get('type') == 'text':
                    return msg['text']['body']
                elif msg.get('type') == 'image':
                    return f"Image message: {msg['image'].get('caption', 'No caption')}"
                elif msg.get('type') == 'document':
                    return f"Document: {msg['document']['filename']} - {msg['document'].get('caption', 'No caption')}"
                elif msg.get('type') == 'audio':
                    return f"Audio message: {msg['audio'].get('caption', 'No caption')}"
                elif msg.get('type') == 'video':
                    return f"Video message: {msg['video'].get('caption', 'No caption')}"
                elif msg.get('type') == 'location':
                    loc = msg['location']
                    return f"Location: {loc['name'] if 'name' in loc else ''}, {loc['address'] if 'address' in loc else ''}"
                elif msg.get('type') == 'contacts':
                    contacts_text = "Contact information received: "
                    for contact in msg['contacts']:
                        contacts_text += f"Name: {contact['name']['formatted_name']}, "
                        if 'phones' in contact:
                            contacts_text += f"Phone: {contact['phones'][0]['wa_id']}; "
                    return contacts_text
        elif 'text' in message_data:
            # Direct text message
            if isinstance(message_data['text'], dict):
                return message_data['text'].get('body', 'No content')
            else:
                return str(message_data['text'])
        else:
            return f"Unsupported message type: {message_data}"

    def _update_dashboard_metrics(self):
        """Update dashboard metrics after creating an action file."""
        dashboard_path = self.vault_path / "Dashboard.md"
        if dashboard_path.exists():
            # Count active tasks in Needs_Action folder
            active_tasks = len(list(self.needs_action.glob("*.md")))

            # Import the update function from utils
            from scripts.utils import update_dashboard_metrics
            update_dashboard_metrics(dashboard_path, active_tasks=active_tasks)

    def process_webhook_payload(self, payload: Dict[str, Any]) -> List[Path]:
        """
        Process a WhatsApp webhook payload and create action files.

        Args:
            payload: Dictionary containing webhook payload

        Returns:
            List of created action file paths
        """
        created_files = []

        if 'entry' in payload:
            for entry in payload['entry']:
                if 'changes' in entry:
                    for change in entry['changes']:
                        if 'value' in change and 'messages' in change['value']:
                            for message in change['value']['messages']:
                                message_id = message.get('id', '')

                                # Check if this message is new (not processed before)
                                if message_id not in self.processed_messages:
                                    action_file = self.create_action_file(message)
                                    created_files.append(action_file)
                                    self.processed_messages.add(message_id)

        return created_files


def main():
    """Command line interface for the WhatsApp watcher."""
    import argparse

    parser = argparse.ArgumentParser(description='WhatsApp Watcher for AI Employee')
    parser.add_argument(
        '--vault-path',
        type=str,
        default='./vault',
        help='Path to the Obsidian vault directory'
    )
    parser.add_argument(
        '--api-url',
        type=str,
        required=True,
        help='WhatsApp Business API URL'
    )
    parser.add_argument(
        '--api-token',
        type=str,
        required=True,
        help='WhatsApp Business API access token'
    )
    parser.add_argument(
        '--phone-number-id',
        type=str,
        required=True,
        help='WhatsApp Business phone number ID'
    )
    parser.add_argument(
        '--webhook-verify-token',
        type=str,
        help='Webhook verification token'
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
    watcher = WhatsAppWatcher(
        vault_path=args.vault_path,
        api_url=args.api_url,
        api_token=args.api_token,
        phone_number_id=args.phone_number_id,
        check_interval=args.interval,
        webhook_verify_token=args.webhook_verify_token
    )

    try:
        # In a real implementation, WhatsApp messages come via webhooks
        # This would typically be implemented as a web server listening for webhooks
        # For this example, we'll just run the polling mechanism
        watcher.run()
    except KeyboardInterrupt:
        print("\nWhatsApp watcher stopped by user.")
    except Exception as e:
        logging.error(f"Error in WhatsApp watcher: {e}")


if __name__ == "__main__":
    main()