"""
Playwright-based Gmail watcher for the Personal AI Employee (Digital FTE) project.
Monitors Gmail inbox using web automation.
"""

import time
import logging
from pathlib import Path
from datetime import datetime
import hashlib
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
import json

# Add the parent directory to the path so we can import the base watcher
sys.path.append(str(Path(__file__).parent.parent))

from watchers.base_watcher import BaseWatcher
from scripts.utils import write_file_with_frontmatter


class PlaywrightGmailWatcher(BaseWatcher):
    """
    Gmail watcher implementation using Playwright for web automation.
    """

    def __init__(
        self,
        vault_path: str,
        email: str,
        password: str,
        check_interval: int = 60,  # Check every minute
        headless: bool = True
    ):
        """
        Initialize the Playwright Gmail watcher.

        Args:
            vault_path: Path to the Obsidian vault directory
            email: Gmail address to monitor
            password: Gmail password (or app password)
            check_interval: Time in seconds between checks for new emails
            headless: Whether to run browser in headless mode
        """
        super().__init__(vault_path, check_interval, channel_type="gmail")

        self.email = email
        self.password = password
        self.headless = headless

        # Track processed emails to avoid duplicates
        self.processed_emails = set()

        # Initially scan for existing emails to avoid processing them
        self._scan_initial_emails()

        self.logger.info(f"PlaywrightGmailWatcher initialized - monitoring: {self.email}")

    def _scan_initial_emails(self):
        """Scan for existing emails initially to avoid processing them as new."""
        # This would require storing email IDs somewhere to track what's already processed
        # For now, we'll just log that we're starting fresh
        self.logger.info("Starting Gmail monitoring - will process new emails from now")

    def _login_to_gmail(self, page):
        """Login to Gmail using Playwright."""
        try:
            page.goto("https://gmail.com")

            # Fill in email
            page.fill('input[type="email"]', self.email)
            page.click('button:has-text("Next")')

            # Wait for password field and fill it
            page.wait_for_selector('input[type="password"]')
            time.sleep(2)  # Give it a moment to load
            page.fill('input[type="password"]', self.password)
            page.click('button:has-text("Next")')

            # Wait for login to complete
            page.wait_for_url("**/mail/**")
            self.logger.info("Successfully logged into Gmail")
            return True

        except Exception as e:
            self.logger.error(f"Error logging into Gmail: {e}")
            return False

    def _get_new_emails(self, page):
        """Get new emails from the Gmail inbox."""
        try:
            # Refresh the inbox
            page.reload()
            time.sleep(3)  # Wait for page to load

            # Find unread emails (they have [ARIA] attributes or specific styling)
            email_selectors = [
                'tr.zA:not(.zE) div.y6',  # Unread emails
                '[role="row"]:not([aria-label*="Read"])',  # Alternative selector
            ]

            emails = []
            for selector in email_selectors:
                try:
                    email_elements = page.query_selector_all(selector)
                    for element in email_elements:
                        # Extract email information
                        try:
                            subject_elem = element.query_selector('span[email]')
                            if subject_elem:
                                subject = subject_elem.inner_text()

                                # Check if this email is new (not processed before)
                                email_id = hashlib.md5(subject.encode()).hexdigest()
                                if email_id not in self.processed_emails:
                                    # Click on email to read content
                                    element.click()
                                    time.sleep(2)

                                    # Extract email content
                                    content_elem = page.query_selector('div.ii.gt div')
                                    if content_elem:
                                        content = content_elem.inner_text()
                                    else:
                                        content = "Could not extract email content"

                                    # Get sender
                                    sender_elem = element.query_selector('span[email]')
                                    sender = sender_elem.get_attribute('name') if sender_elem else "Unknown"

                                    emails.append({
                                        'id': email_id,
                                        'subject': subject,
                                        'sender': sender,
                                        'content': content,
                                        'timestamp': datetime.now().isoformat()
                                    })
                                    self.processed_emails.add(email_id)
                        except Exception as e:
                            self.logger.error(f"Error processing email element: {e}")
                            continue
                    break  # If we found emails with one selector, break

                except Exception as e:
                    self.logger.debug(f"Selector {selector} failed: {e}")
                    continue

            return emails

        except Exception as e:
            self.logger.error(f"Error getting emails: {e}")
            return []

    def check_for_updates(self):
        """Check for new emails in Gmail."""
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            page = browser.new_page()

            try:
                # Login to Gmail
                if not self._login_to_gmail(page):
                    browser.close()
                    return []

                # Get new emails
                new_emails = self._get_new_emails(page)

                browser.close()
                return new_emails

            except Exception as e:
                self.logger.error(f"Error in check_for_updates: {e}")
                if 'browser' in locals():
                    browser.close()
                return []

    def create_action_file(self, email_data):
        """Create an action file in the Needs_Action folder for the detected email."""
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
            'received_time': email_data['timestamp'],
            'status': 'pending',
            'priority': 'medium',
            'channel': 'gmail'
        }

        # Create content for the action file
        content = f"""New email detected via Playwright Gmail watcher.

## Email Details
- **Subject**: {email_data['subject']}
- **Sender**: {email_data['sender']}
- **Received**: {email_data['timestamp']}
- **Email ID**: {email_data['id']}

## Email Content
{email_data['content']}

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
    """Command line interface for the Playwright Gmail watcher."""
    import argparse

    parser = argparse.ArgumentParser(description='Playwright Gmail Watcher for AI Employee')
    parser.add_argument('--vault-path', type=str, default='./vault', help='Path to the Obsidian vault directory')
    parser.add_argument('--email', type=str, required=True, help='Gmail address to monitor')
    parser.add_argument('--password', type=str, required=True, help='Gmail password or app password')
    parser.add_argument('--interval', type=int, default=60, help='Interval in seconds between checks (default: 60)')
    parser.add_argument('--headless', action='store_true', help='Run browser in headless mode')
    parser.add_argument('--verbose', action='store_true', help='Enable verbose logging')

    args = parser.parse_args()

    # Set up logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
    )

    # Create and start the watcher
    watcher = PlaywrightGmailWatcher(
        vault_path=args.vault_path,
        email=args.email,
        password=args.password,
        check_interval=args.interval,
        headless=args.headless
    )

    try:
        watcher.run()
    except KeyboardInterrupt:
        print("\nPlaywright Gmail watcher stopped by user.")
    except Exception as e:
        logging.error(f"Error in Playwright Gmail watcher: {e}")


if __name__ == "__main__":
    main()