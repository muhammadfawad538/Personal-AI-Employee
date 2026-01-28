"""
Approval processor for the Personal AI Employee (Digital FTE) project.

This module handles the human-in-the-loop approval workflows, creating approval requests
for sensitive operations and managing the approval/rejection process.
"""

import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
import yaml
import re

# Add the parent directory to the path so we can import utilities
import sys
sys.path.append(str(Path(__file__).parent.parent))

from scripts.utils import write_file_with_frontmatter, read_file_with_frontmatter
from processors.audit_trail import audit_trail


class ApprovalProcessor:
    """
    Processor for handling human-in-the-loop approval workflows.
    """

    def __init__(self, vault_path: str = "./vault"):
        """
        Initialize the approval processor.

        Args:
            vault_path: Path to the Obsidian vault directory
        """
        self.vault_path = Path(vault_path)
        self.approval_queue_dir = self.vault_path / "Approval_Queue"
        self.needs_action_dir = self.vault_path / "Needs_Action"
        self.company_handbook_path = self.vault_path / "Company_Handbook.md"

        # Create Approval_Queue directory if it doesn't exist
        self.approval_queue_dir.mkdir(parents=True, exist_ok=True)

        # Set up logging
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.INFO)

        # Create console handler if none exists
        if not self.logger.handlers:
            import sys
            handler = logging.StreamHandler(sys.stdout)
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)

    def check_needs_approval(self, action_file_path: Path) -> bool:
        """
        Check if an action file requires human approval based on company handbook rules.

        Args:
            action_file_path: Path to the action file to check

        Returns:
            True if approval is needed, False otherwise
        """
        try:
            # Read the action file
            with open(action_file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Check company handbook for approval rules
            approval_thresholds = self._get_approval_thresholds_from_handbook()

            # Check if this action meets any criteria for approval
            for rule in approval_thresholds:
                if self._matches_approval_rule(content, rule):
                    self.logger.info(f"Action {action_file_path.name} requires approval based on rule: {rule}")
                    return True

            # Additional checks for sensitive operations
            if self._contains_sensitive_operations(content):
                self.logger.info(f"Action {action_file_path.name} contains sensitive operations requiring approval")
                return True

            return False

        except Exception as e:
            self.logger.error(f"Error checking if action needs approval: {e}")
            return False  # Default to requiring approval if uncertain

    def _get_approval_thresholds_from_handbook(self) -> List[str]:
        """
        Extract approval threshold rules from the company handbook.

        Returns:
            List of approval threshold rules
        """
        try:
            if not self.company_handbook_path.exists():
                return []

            with open(self.company_handbook_path, 'r', encoding='utf-8') as f:
                handbook_content = f.read()

            # Extract approval threshold section
            approval_section_match = re.search(
                r'### Approval Thresholds(.*?)\n### |\Z',
                handbook_content,
                re.DOTALL
            )

            if not approval_section_match:
                return []

            approval_section = approval_section_match.group(1)

            # Extract individual rules (lines starting with '- ')
            rules = []
            for line in approval_section.split('\n'):
                if line.strip().startswith('- '):
                    rule = line.strip()[2:]  # Remove '- ' prefix
                    rules.append(rule.lower())

            return rules

        except Exception as e:
            self.logger.error(f"Error extracting approval thresholds from handbook: {e}")
            # Return default thresholds if extraction fails
            return [
                "payments over $100 require human approval",
                "new vendor relationships require human approval",
                "contract negotiations require human approval",
                "legal matters require human approval",
                "actions involving social media posts, email communications to external parties, and file access from new sources require review"
            ]

    def _matches_approval_rule(self, content: str, rule: str) -> bool:
        """
        Check if content matches an approval rule.

        Args:
            content: Content to check
            rule: Approval rule to match against

        Returns:
            True if content matches the rule, False otherwise
        """
        content_lower = content.lower()
        rule_lower = rule.lower()

        # Look for key phrases that indicate the rule applies
        if "payment" in rule_lower and "payment" in content_lower:
            # Check if payment amount exceeds threshold if specified
            payment_match = re.search(r'payment.*?\$(\d+)', content_lower)
            if payment_match:
                amount = int(payment_match.group(1))
                # Extract threshold from rule (e.g., "payments over $100")
                threshold_match = re.search(r'\$(\d+)', rule_lower)
                if threshold_match:
                    threshold = int(threshold_match.group(1))
                    return amount > threshold

            # If no specific amount mentioned in content but rule suggests payment, require approval
            return True

        elif "vendor" in rule_lower and "vendor" in content_lower:
            return True
        elif "contract" in rule_lower and ("contract" in content_lower or "agreement" in content_lower):
            return True
        elif "legal" in rule_lower and ("legal" in content_lower or "lawyer" in content_lower or "attorney" in content_lower):
            return True
        elif "social media" in rule_lower and ("social" in content_lower or "post" in content_lower):
            return True
        elif "email" in rule_lower and "email" in content_lower:
            return True

        return False

    def _contains_sensitive_operations(self, content: str) -> bool:
        """
        Check if content contains other sensitive operations requiring approval.

        Args:
            content: Content to check

        Returns:
            True if content contains sensitive operations, False otherwise
        """
        sensitive_keywords = [
            'financial', 'transaction', 'bank', 'account', 'credit card', 'debit card',
            'salary', 'payroll', 'compensation', 'confidential', 'private', 'secret',
            'personal information', 'pii', 'customer data', 'employee data',
            'medical', 'health', 'insurance', 'tax', 'audit', 'compliance'
        ]

        content_lower = content.lower()
        return any(keyword in content_lower for keyword in sensitive_keywords)

    def create_approval_request(self, action_file_path: Path, reason: str = "") -> Optional[Path]:
        """
        Create an approval request file in the Approval_Queue directory.

        Args:
            action_file_path: Path to the original action file requiring approval
            reason: Reason why approval is needed

        Returns:
            Path to the created approval request file, or None if failed
        """
        try:
            # Read the original action file
            with open(action_file_path, 'r', encoding='utf-8') as f:
                original_content = f.read()

            # Generate a unique filename for the approval request
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            original_name = action_file_path.stem
            request_id = f"REQ_{timestamp}_{original_name}"

            approval_file_path = self.approval_queue_dir / f"{request_id}.md"

            # Determine request type based on content
            request_type = self._determine_request_type(original_content)

            # Create frontmatter with approval request information
            frontmatter = {
                'request_type': request_type,
                'created': datetime.now().isoformat(),
                'expires': (datetime.now() + timedelta(days=7)).isoformat(),  # Expires in 7 days
                'urgency': self._determine_urgency(original_content),
                'original_file': str(action_file_path),
                'status': 'pending',
                'initiated_by': 'system'  # Could be Claude, watcher, etc.
            }

            # Create content for the approval request
            content = self._format_approval_request_content(
                original_content,
                action_file_path.name,
                reason
            )

            # Write the approval request file with frontmatter
            write_file_with_frontmatter(approval_file_path, frontmatter, content)

            self.logger.info(f"Created approval request: {approval_file_path.name}")

            # Log the approval request in the audit trail
            audit_trail.log_action(
                action_type="approval_request_created",
                initiator="system",
                result="success",
                details=f"Approval request created for {action_file_path.name}: {reason}",
                approved_by=None
            )

            return approval_file_path

        except Exception as e:
            self.logger.error(f"Error creating approval request: {e}")

            # Log the failure in the audit trail
            audit_trail.log_action(
                action_type="approval_request_creation_failed",
                initiator="system",
                result="failure",
                details=f"Failed to create approval request for {action_file_path.name}, error: {str(e)}",
                approved_by=None
            )

            return None

    def _determine_request_type(self, content: str) -> str:
        """
        Determine the type of approval request based on content.

        Args:
            content: Content to analyze

        Returns:
            Request type string
        """
        content_lower = content.lower()

        if any(word in content_lower for word in ['payment', 'money', 'financial', 'transaction', 'bank']):
            return 'financial'
        elif any(word in content_lower for word in ['vendor', 'supplier', 'contractor']):
            return 'relationship'
        elif any(word in content_lower for word in ['contract', 'agreement', 'legal', 'lawyer', 'attorney']):
            return 'legal'
        elif any(word in content_lower for word in ['social', 'media', 'post', 'tweet', 'facebook', 'linkedin']):
            return 'social_media'
        elif any(word in content_lower for word in ['email', 'communication', 'message']):
            return 'communication'
        else:
            return 'other'

    def _determine_urgency(self, content: str) -> str:
        """
        Determine the urgency level of the request based on content.

        Args:
            content: Content to analyze

        Returns:
            Urgency level string
        """
        content_lower = content.lower()
        urgency_keywords = {
            'critical': ['urgent', 'asap', 'immediately', 'emergency', 'critical', 'important'],
            'high': ['soon', 'quickly', 'fast', 'today', 'within'],
            'medium': [],
            'low': ['whenever', 'when possible', 'eventually']
        }

        for level, keywords in urgency_keywords.items():
            if any(keyword in content_lower for keyword in keywords):
                return level

        return 'medium'  # Default to medium urgency

    def _format_approval_request_content(self, original_content: str, original_filename: str, reason: str) -> str:
        """
        Format the content for an approval request.

        Args:
            original_content: Original action file content
            original_filename: Name of the original file
            reason: Reason why approval is needed

        Returns:
            Formatted approval request content
        """
        content = f"""# Approval Request: {original_filename}

## Details
- **Original File**: {original_filename}
- **Reason for Approval**: {reason or 'Automatically flagged based on content analysis'}

## Original Action Content
{original_content}

## Action Required
Please review this action and either approve or reject it.

- [ ] Approve - Allow the system to proceed with this action
- [ ] Reject - Cancel this action
- [ ] Need more information - Add comments below

## Notes
Add any comments or questions here before approving or rejecting.
"""

        return content

    def process_approval_response(self, approval_file_path: Path, response: str, approver: str = "human") -> bool:
        """
        Process an approval response (approve/reject) and handle accordingly.

        Args:
            approval_file_path: Path to the approval request file
            response: Response ('approve', 'reject', or 'more_info')
            approver: Who provided the approval (default: 'human')

        Returns:
            True if processed successfully, False otherwise
        """
        try:
            # Read the approval file to get original file info
            frontmatter, content = read_file_with_frontmatter(approval_file_path)

            original_file_path_str = frontmatter.get('original_file', '')
            if not original_file_path_str:
                self.logger.error(f"No original file specified in approval request: {approval_file_path}")
                return False

            original_file_path = Path(original_file_path_str)

            # Update the approval request status
            new_status = 'approved' if response.lower() == 'approve' else 'rejected'
            frontmatter['status'] = new_status
            frontmatter['approved_by'] = approver
            frontmatter['approved_on'] = datetime.now().isoformat()

            # Write the updated approval file
            write_file_with_frontmatter(approval_file_path, frontmatter, content)

            if response.lower() == 'approve':
                # If approved, move the original action file back to Needs_Action for processing
                if original_file_path.exists():
                    # For now, we'll just log that the action can proceed
                    # In a real implementation, you might move the file back to Needs_Action
                    self.logger.info(f"Action approved - original file {original_file_path.name} can now be processed")

                    # Log the approval in the audit trail
                    audit_trail.log_action(
                        action_type="action_approved",
                        initiator="human",
                        result="success",
                        details=f"Action approved by {approver}: {original_file_path.name}",
                        approved_by=approver
                    )

            elif response.lower() == 'reject':
                # If rejected, move the original action file to Done with a rejection note
                if original_file_path.exists():
                    done_path = self.vault_path / "Done" / original_file_path.name
                    # For now, we'll just log that the action was rejected
                    self.logger.info(f"Action rejected - original file {original_file_path.name} should be handled accordingly")

                    # Log the rejection in the audit trail
                    audit_trail.log_action(
                        action_type="action_rejected",
                        initiator="human",
                        result="success",
                        details=f"Action rejected by {approver}: {original_file_path.name}",
                        approved_by=approver
                    )

            elif response.lower() == 'more_info':
                # If more info requested, keep in Approval_Queue but update status
                self.logger.info(f"More info requested for action: {original_file_path.name}")

                # Log the request for more info in the audit trail
                audit_trail.log_action(
                    action_type="info_requested",
                    initiator="human",
                    result="success",
                    details=f"More info requested by {approver}: {original_file_path.name}",
                    approved_by=approver
                )

            else:
                self.logger.warning(f"Unknown response '{response}' for approval: {approval_file_path.name}")
                return False

            self.logger.info(f"Processed approval response ({response}) for: {original_file_path.name}")
            return True

        except Exception as e:
            self.logger.error(f"Error processing approval response: {e}")

            # Log the failure in the audit trail
            audit_trail.log_action(
                action_type="approval_processing_failed",
                initiator="system",
                result="failure",
                details=f"Failed to process approval response for {approval_file_path.name}, error: {str(e)}",
                approved_by=approver
            )

            return False

    def get_pending_approvals(self) -> List[Path]:
        """
        Get a list of all pending approval requests.

        Returns:
            List of paths to pending approval request files
        """
        try:
            pending_approvals = []
            for file_path in self.approval_queue_dir.glob("*.md"):
                frontmatter, _ = read_file_with_frontmatter(file_path)
                if frontmatter.get('status', 'pending').lower() == 'pending':
                    pending_approvals.append(file_path)

            return pending_approvals

        except Exception as e:
            self.logger.error(f"Error getting pending approvals: {e}")
            return []

    def check_for_expired_approvals(self) -> List[Path]:
        """
        Check for and return any expired approval requests.

        Returns:
            List of paths to expired approval request files
        """
        try:
            expired_approvals = []
            for file_path in self.approval_queue_dir.glob("*.md"):
                frontmatter, _ = read_file_with_frontmatter(file_path)

                expires_str = frontmatter.get('expires')
                if expires_str:
                    try:
                        expires = datetime.fromisoformat(expires_str.replace('Z', '+00:00'))
                        if datetime.now() >= expires:
                            expired_approvals.append(file_path)

                            # Log the expiration in the audit trail
                            audit_trail.log_action(
                                action_type="approval_expired",
                                initiator="system",
                                result="success",
                                details=f"Approval request expired: {file_path.name}",
                                approved_by=None
                            )
                    except ValueError:
                        # Invalid date format, skip
                        continue

            return expired_approvals

        except Exception as e:
            self.logger.error(f"Error checking for expired approvals: {e}")
            return []


# Global instance for easy access
approval_processor = ApprovalProcessor()