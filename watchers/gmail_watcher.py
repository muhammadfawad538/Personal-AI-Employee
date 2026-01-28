"""
Gmail watcher for the Personal AI Employee (Digital FTE) project.

This watcher monitors a Gmail account for new emails and creates
action files in the /Needs_Action folder when relevant emails are received.
"""

import time
import logging
from pathlib import Path
from datetime import datetime
import hashlib
import pickle
import os
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from typing import List, Dict, Any, Optional

# Add the parent directory to the path so we can import the base watcher
import sys
sys.path.append(str(Path(__file__).parent.parent))

from watchers.base_watcher import BaseWatcher
from scripts.utils import write_file_with_frontmatter


class GmailWatcher(BaseWatcher):
    """
    Gmail watcher implementation that monitors a Gmail account for new emails.
    """

    # Scopes required for Gmail API
    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

    def __init__(
        self,
        vault_path: str,
        credentials_file: str = "credentials.json",
        token_file: str = "token.pickle",
        check_interval: int = 60,  # Check every minute
        label_filter: str = "UNREAD"  # Only process unread emails by default
    ):
        """
        Initialize the Gmail watcher.

        Args:
            vault_path: Path to the Obsidian vault directory
            credentials_file: Path to the Google API credentials file
            token_file: Path to the saved authentication token file
            check_interval: Time in seconds between checks for new emails
            label_filter: Gmail label to filter by (e.g., 'INBOX', 'UNREAD', 'CATEGORY_UPDATES')
        """
        super().__init__(vault_path, check_interval, channel_type="gmail")

        self.credentials_file = credentials_file
        self.token_file = token_file
        self.label_filter = label_filter

        # Authenticate and set up Gmail service
        self.service = self._authenticate()

        # Track processed emails to avoid duplicates
        self.processed_emails = set()

        # Initially scan for existing emails to avoid processing them
        self._scan_initial_emails()

        self.logger.info(f"GmailWatcher initialized - monitoring for emails with label: {self.label_filter}")

    def _authenticate(self):
        """
        Authenticate with Google API and return the Gmail service object.

        Returns:
            Gmail service object
        """
        creds = None

        # Load existing token if available
        if os.path.exists(self.token_file):
            try:
                with open(self.token_file, 'rb') as token:
                    creds = pickle.load(token)
            except Exception as e:
                self.logger.warning(f"Could not load existing token: {e}")
                creds = None

        # If no valid credentials, get new ones
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as e:
                    self.logger.warning(f"Token refresh failed: {e}")
                    # If refresh fails, delete the token file and start fresh
                    if os.path.exists(self.token_file):
                        os.remove(self.token_file)
                    creds = None  # Reset creds to trigger new authentication

            if not creds or not creds.valid:
                if not os.path.exists(self.credentials_file):
                    self.logger.error(f"Credentials file not found: {self.credentials_file}")
                    self.logger.error("Please create credentials.json from Google Cloud Console")
                    return None

                try:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, self.SCOPES)

                    # Use a specific port to avoid issues
                    creds = flow.run_local_server(host='localhost', port=8080)

                    # Save credentials for next run
                    with open(self.token_file, 'wb') as token:
                        pickle.dump(creds, token)

                except Exception as e:
                    self.logger.error(f"Local server authentication failed: {e}")
                    # Try alternative flow if the local server method fails
                    try:
                        print("Attempting console-based authentication...")
                        print("Please visit the URL below to authorize the application:")
                        flow = InstalledAppFlow.from_client_secrets_file(
                            self.credentials_file, self.SCOPES)
                        creds = flow.run_console()

                        # Save credentials for next run
                        with open(self.token_file, 'wb') as token:
                            pickle.dump(creds, token)

                    except Exception as e2:
                        self.logger.error(f"Console authentication also failed: {e2}")
                        print("\nAuthentication failed. Please ensure:")
                        print("1. You have a valid credentials.json file")
                        print("2. The file is for a 'Desktop application' type in Google Cloud Console")
                        print("3. You have internet connectivity")
                        print("4. You have installed required dependencies: pip install google-api-python-client google-auth google-auth-oauthlib google-auth-httplib2")
                        return None

        # Build the Gmail service
        try:
            service = build('gmail', 'v1', credentials=creds)
            self.logger.info("Successfully authenticated with Gmail API")
            return service
        except Exception as e:
            self.logger.error(f"Failed to build Gmail service: {e}")
            return None

    def _scan_initial_emails(self):
        """
        Scan for existing emails initially to avoid processing them as new.
        """
        if not self.service:
            return

        try:
            results = self.service.users().messages().list(
                userId='me',
                labelIds=[self.label_filter] if self.label_filter else None
            ).execute()

            messages = results.get('messages', [])
            for msg in messages:
                self.processed_emails.add(msg['id'])

        except Exception as e:
            self.logger.error(f"Error scanning initial emails: {e}")

    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Check for new emails in the Gmail account.

        Returns:
            List of new email dictionaries to process
        """
        if not self.service:
            self.logger.error("Gmail service not available")
            return []

        try:
            results = self.service.users().messages().list(
                userId='me',
                labelIds=[self.label_filter] if self.label_filter else None
            ).execute()

            messages = results.get('messages', [])
            new_emails = []

            for msg in messages:
                email_id = msg['id']

                # Check if this email is new (not processed before)
                if email_id not in self.processed_emails:
                    # Get the email details
                    email_details = self._get_email_details(email_id)
                    if email_details:
                        new_emails.append(email_details)
                        self.processed_emails.add(email_id)

            return new_emails

        except Exception as e:
            self.logger.error(f"Error checking for new emails: {e}")
            return []

    def _get_email_details(self, email_id: str) -> Optional[Dict[str, Any]]:
        """
        Get details for a specific email.

        Args:
            email_id: ID of the email to get details for

        Returns:
            Dictionary with email details, or None if error
        """
        try:
            message = self.service.users().messages().get(
                userId='me',
                id=email_id
            ).execute()

            # Extract email headers and payload
            headers = {h['name']: h['value'] for h in message['payload'].get('headers', [])}
            subject = headers.get('Subject', 'No Subject')
            sender = headers.get('From', 'Unknown Sender')
            date = headers.get('Date', '')

            # Extract email body
            body = self._extract_body(message['payload'])

            return {
                'id': email_id,
                'subject': subject,
                'sender': sender,
                'date': date,
                'body': body,
                'received_time': datetime.now().isoformat()
            }

        except Exception as e:
            self.logger.error(f"Error getting email details for {email_id}: {e}")
            return None

    def _extract_body(self, payload: Dict[str, Any]) -> str:
        """
        Extract the body of an email from the payload.

        Args:
            payload: Gmail API payload object

        Returns:
            Email body as string
        """
        body = ""

        # Handle multipart messages
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    import base64
                    body_data = part['body']['data']
                    body = base64.urlsafe_b64decode(body_data).decode('utf-8')
                    break
        else:
            # Handle simple messages
            if 'body' in payload and 'data' in payload['body']:
                import base64
                body_data = payload['body']['data']
                body = base64.urlsafe_b64decode(body_data).decode('utf-8')

        return body

    def create_action_file(self, email_data: Dict[str, Any]) -> Path:
        """
        Create an action file in the Needs_Action folder for the detected email.

        Args:
            email_data: Dictionary containing email information

        Returns:
            Path to the created action file
        """
        # Generate a unique filename based on the email and timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        subject_clean = "".join(c for c in email_data['subject'] if c.isalnum() or c in (' ', '-', '_')).rstrip()
        subject_hash = hashlib.md5(email_data['id'].encode()).hexdigest()[:8]

        # Create the action file name
        action_filename = f"EMAIL_{subject_hash}_{timestamp}_{subject_clean[:50]}.md".replace(' ', '_').replace('__', '_')
        action_filepath = self.needs_action / action_filename

        # Create frontmatter with email information
        frontmatter = {
            'type': 'gmail',
            'email_id': email_data['id'],
            'subject': email_data['subject'],
            'sender': email_data['sender'],
            'received_date': email_data['date'],
            'created': email_data['received_time'],
            'status': 'pending',
            'priority': 'medium',
            'channel': 'gmail'
        }

        # Create content for the action file
        content = f"""New email received via Gmail watcher.

## Email Details
- **Subject**: {email_data['subject']}
- **Sender**: {email_data['sender']}
- **Received**: {email_data['date']}
- **Email ID**: {email_data['id']}

## Email Body
{email_data['body']}

## Recommended Actions
- [ ] Review email content
- [ ] Determine appropriate response
- [ ] Take required action
- [ ] Move to /Done when complete
"""

        # Write the action file with frontmatter
        write_file_with_frontmatter(action_filepath, frontmatter, content)

        # Update dashboard metrics
        self._update_dashboard_metrics()

        self.logger.info(f"Created action file for email: {email_data['subject']}")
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


def main():
    """Command line interface for the Gmail watcher."""
    import argparse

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
    watcher = GmailWatcher(
        vault_path=args.vault_path,
        credentials_file=args.credentials_file,
        token_file=args.token_file,
        check_interval=args.interval,
        label_filter=args.label_filter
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


if __name__ == "__main__":
    main()