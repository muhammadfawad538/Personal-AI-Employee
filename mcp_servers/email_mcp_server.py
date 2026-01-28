"""
Email MCP server for the Personal AI Employee (Digital FTE) project.

This MCP server handles sending emails as part of the perception → reasoning → action loop,
executing actions based on completed Plan.md files or other triggers.
"""

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

# Add the parent directory to the path so we can import the base MCP server
import sys
sys.path.append(str(Path(__file__).parent.parent))

from mcp_servers.base_mcp_server import BaseMCP
from processors.audit_trail import audit_trail


class EmailMCP(BaseMCP):
    """
    Email MCP server implementation that sends emails based on action plans.
    """

    def __init__(
        self,
        smtp_server: str,
        smtp_port: int,
        email_address: str,
        password: str,
        use_tls: bool = True
    ):
        """
        Initialize the email MCP server.

        Args:
            smtp_server: SMTP server address (e.g., smtp.gmail.com)
            smtp_port: SMTP port (e.g., 587 for TLS, 465 for SSL)
            email_address: Email address to send from
            password: App password or access token
            use_tls: Whether to use TLS encryption
        """
        super().__init__(
            name="email",
            capabilities=["send_email", "send_html_email", "attach_files"],
            credentials={
                "smtp_server": smtp_server,
                "smtp_port": smtp_port,
                "email_address": email_address,
                "password": password,
                "use_tls": use_tls
            }
        )

        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.email_address = email_address
        self.password = password
        self.use_tls = use_tls

        self.logger.info(f"EmailMCP initialized - ready to send emails from {self.email_address}")

    def execute_action(self, action_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute an email action based on the provided action data.

        Args:
            action_data: Dictionary containing email action details
                Required keys: 'to', 'subject', 'body'
                Optional keys: 'cc', 'bcc', 'html_body', 'attachments'

        Returns:
            Dictionary with action execution results
        """
        try:
            # Validate required fields
            required_fields = ['to', 'subject', 'body']
            missing_fields = [field for field in required_fields if field not in action_data]

            if missing_fields:
                raise ValueError(f"Missing required fields: {missing_fields}")

            # Send the email
            success = self._send_email(
                to=action_data['to'],
                subject=action_data['subject'],
                body=action_data['body'],
                cc=action_data.get('cc'),
                bcc=action_data.get('bcc'),
                html_body=action_data.get('html_body'),
                attachments=action_data.get('attachments', [])
            )

            if success:
                result = {
                    'success': True,
                    'message': f"Email sent successfully to {action_data['to']}",
                    'timestamp': datetime.now().isoformat()
                }

                # Log successful action in audit trail
                audit_trail.log_action(
                    action_type="email_sent",
                    initiator="email_mcp_server",
                    result="success",
                    details=f"Email sent to {action_data['to']}, subject: {action_data['subject']}",
                    approved_by=action_data.get('approved_by', 'automated')
                )

                # Update last action
                self.log_action_execution("email_sent", "success", f"Sent to {action_data['to']}")

            else:
                result = {
                    'success': False,
                    'message': f"Failed to send email to {action_data['to']}",
                    'timestamp': datetime.now().isoformat()
                }

                # Log failed action in audit trail
                audit_trail.log_action(
                    action_type="email_sent",
                    initiator="email_mcp_server",
                    result="failure",
                    details=f"Failed to send email to {action_data['to']}, subject: {action_data['subject']}",
                    approved_by=action_data.get('approved_by', 'automated')
                )

                # Update last action
                self.log_action_execution("email_sent", "failure", f"Failed to send to {action_data['to']}")

            return result

        except Exception as e:
            self.logger.error(f"Error executing email action: {e}")

            # Log error in audit trail
            audit_trail.log_action(
                action_type="email_sent",
                initiator="email_mcp_server",
                result="failure",
                details=f"Exception occurred while sending email: {str(e)}",
                approved_by=action_data.get('approved_by', 'automated')
            )

            return {
                'success': False,
                'message': f"Error sending email: {str(e)}",
                'timestamp': datetime.now().isoformat()
            }

    def _send_email(
        self,
        to: str,
        subject: str,
        body: str,
        cc: Optional[str] = None,
        bcc: Optional[str] = None,
        html_body: Optional[str] = None,
        attachments: List[str] = []
    ) -> bool:
        """
        Send an email with the specified parameters.

        Args:
            to: Recipient email address
            subject: Email subject
            body: Plain text email body
            cc: CC recipient (optional)
            bcc: BCC recipient (optional)
            html_body: HTML email body (optional)
            attachments: List of file paths to attach (optional)

        Returns:
            True if email was sent successfully, False otherwise
        """
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.email_address
            msg['To'] = to
            msg['Subject'] = subject

            if cc:
                msg['Cc'] = cc

            # Add plain text body
            msg.attach(MIMEText(body, 'plain'))

            # Add HTML body if provided
            if html_body:
                msg.attach(MIMEText(html_body, 'html'))

            # Add attachments if provided
            for attachment_path in attachments:
                try:
                    with open(attachment_path, "rb") as attachment:
                        part = MIMEBase('application', 'octet-stream')
                        part.set_payload(attachment.read())

                    encoders.encode_base64(part)
                    part.add_header(
                        'Content-Disposition',
                        f'attachment; filename= {Path(attachment_path).name}'
                    )
                    msg.attach(part)
                except Exception as e:
                    self.logger.error(f"Could not attach file {attachment_path}: {e}")

            # Combine all recipients
            all_recipients = [to]
            if cc:
                all_recipients.extend(cc.split(','))
            if bcc:
                all_recipients.extend(bcc.split(','))

            # Create server connection
            context = ssl.create_default_context()

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                if self.use_tls:
                    server.starttls(context=context)
                server.login(self.email_address, self.password)

                # Send email
                text = msg.as_string()
                server.sendmail(self.email_address, all_recipients, text)

            self.logger.info(f"Email sent successfully to {to}")
            return True

        except Exception as e:
            self.logger.error(f"Error sending email: {e}")
            return False

    def send_simple_email(self, to: str, subject: str, body: str) -> Dict[str, Any]:
        """
        Convenience method to send a simple email.

        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body

        Returns:
            Dictionary with action execution results
        """
        action_data = {
            'to': to,
            'subject': subject,
            'body': body
        }
        return self.execute_action(action_data)

    def send_html_email(self, to: str, subject: str, html_body: str, text_body: str = None) -> Dict[str, Any]:
        """
        Send an HTML email with optional plain text fallback.

        Args:
            to: Recipient email address
            subject: Email subject
            html_body: HTML email content
            text_body: Plain text fallback (optional)

        Returns:
            Dictionary with action execution results
        """
        action_data = {
            'to': to,
            'subject': subject,
            'body': text_body or html_body,
            'html_body': html_body
        }
        return self.execute_action(action_data)


def main():
    """Command line interface for testing the email MCP server."""
    import argparse

    parser = argparse.ArgumentParser(description='Email MCP Server for AI Employee')
    parser.add_argument('--smtp-server', required=True, help='SMTP server address')
    parser.add_argument('--smtp-port', type=int, required=True, help='SMTP port')
    parser.add_argument('--email', required=True, help='Email address to send from')
    parser.add_argument('--password', required=True, help='Email password or app password')
    parser.add_argument('--to', required=True, help='Recipient email address')
    parser.add_argument('--subject', required=True, help='Email subject')
    parser.add_argument('--body', required=True, help='Email body')
    parser.add_argument('--use-tls', action='store_true', help='Use TLS encryption')
    parser.add_argument('--verbose', action='store_true', help='Enable verbose logging')

    args = parser.parse_args()

    # Set up logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
    )

    # Create email MCP server
    email_mcp = EmailMCP(
        smtp_server=args.smtp_server,
        smtp_port=args.smtp_port,
        email_address=args.email,
        password=args.password,
        use_tls=args.use_tls
    )

    # Execute the email action
    action_data = {
        'to': args.to,
        'subject': args.subject,
        'body': args.body
    }

    result = email_mcp.execute_action(action_data)
    print(result['message'])


if __name__ == "__main__":
    main()