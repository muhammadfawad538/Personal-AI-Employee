"""
Audit trail processor for the Personal AI Employee (Digital FTE) project.

This module provides comprehensive logging of all automated and approved actions
in the system, maintaining a complete audit trail as required by the Silver tier specification.
"""

import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional


class AuditTrailProcessor:
    """
    Processor for maintaining comprehensive audit trails of all system actions.
    """

    def __init__(self, vault_path: str = "./vault"):
        """
        Initialize the audit trail processor.

        Args:
            vault_path: Path to the Obsidian vault directory
        """
        self.vault_path = Path(vault_path)
        self.audit_log_path = self.vault_path / "audit_log.md"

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

    def log_action(
        self,
        action_type: str,
        initiator: str,
        result: str,
        details: str = "",
        approved_by: Optional[str] = None
    ) -> bool:
        """
        Log an action to the audit trail.

        Args:
            action_type: Type of action taken (processed_email, sent_message, created_plan, etc.)
            initiator: What caused the action (watcher, Claude, MCP_server, human)
            result: Outcome of the action (success, partial_success, failure)
            details: Additional information about the action
            approved_by: If human approval was required, who approved it

        Returns:
            True if successfully logged, False otherwise
        """
        try:
            # Create the audit entry
            audit_entry = self._format_audit_entry(
                action_type=action_type,
                initiator=initiator,
                result=result,
                details=details,
                approved_by=approved_by
            )

            # Append to audit log file
            with open(self.audit_log_path, "a", encoding="utf-8") as f:
                f.write(audit_entry + "\n")

            self.logger.info(f"Audit entry created: {action_type} - {result}")
            return True

        except Exception as e:
            self.logger.error(f"Failed to create audit entry: {e}")
            return False

    def _format_audit_entry(
        self,
        action_type: str,
        initiator: str,
        result: str,
        details: str = "",
        approved_by: Optional[str] = None
    ) -> str:
        """
        Format an audit entry in markdown format.

        Args:
            action_type: Type of action taken
            initiator: What caused the action
            result: Outcome of the action
            details: Additional information about the action
            approved_by: If human approval was required, who approved it

        Returns:
            Formatted audit entry string
        """
        timestamp = datetime.now().isoformat()

        entry = f"""
## Audit Entry: {timestamp}

- **Timestamp**: {timestamp}
- **Action Type**: {action_type}
- **Initiator**: {initiator}
- **Result**: {result}
- **Details**: {details or 'N/A'}
- **Approved By**: {approved_by or 'N/A'}

---
"""
        return entry.strip()

    def validate_audit_integrity(self) -> bool:
        """
        Validate that the audit trail exists and has proper structure.

        Returns:
            True if audit trail is valid, False otherwise
        """
        if not self.audit_log_path.exists():
            # Create initial audit log file
            with open(self.audit_log_path, "w", encoding="utf-8") as f:
                f.write("# Audit Log\n\n")
                f.write("This file contains a complete audit trail of all system actions.\n\n")

            self.logger.info("Initial audit log created")
            return True

        # Check if file has proper structure
        try:
            with open(self.audit_log_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Verify it's a valid audit log file
            if "# Audit Log" in content:
                return True
            else:
                # File exists but isn't properly formatted, recreate it
                backup_path = self.audit_log_path.with_suffix(".backup")
                self.audit_log_path.rename(backup_path)

                with open(self.audit_log_path, "w", encoding="utf-8") as f:
                    f.write("# Audit Log\n\n")
                    f.write("This file contains a complete audit trail of all system actions.\n\n")

                self.logger.warning(f"Invalid audit log file backed up to {backup_path}")
                return True

        except Exception as e:
            self.logger.error(f"Error validating audit trail: {e}")
            return False

    def get_audit_summary(self) -> Dict[str, Any]:
        """
        Get a summary of audit trail statistics.

        Returns:
            Dictionary with audit trail statistics
        """
        if not self.audit_log_path.exists():
            return {
                'total_entries': 0,
                'first_entry': None,
                'last_entry': None,
                'success_count': 0,
                'failure_count': 0
            }

        try:
            with open(self.audit_log_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Count entries (each audit entry starts with "## Audit Entry:")
            entries = content.count("## Audit Entry:")

            # Count success and failure results
            success_count = content.lower().count("- **result**: success")
            failure_count = content.lower().count("- **result**: failure")

            # Find first and last timestamps
            lines = content.split('\n')
            first_timestamp = None
            last_timestamp = None

            for line in lines:
                if line.strip().startswith("- **Timestamp**"):
                    timestamp = line.split(": ", 1)[1].strip()
                    if not first_timestamp:
                        first_timestamp = timestamp
                    last_timestamp = timestamp

            return {
                'total_entries': entries,
                'first_entry': first_timestamp,
                'last_entry': last_timestamp,
                'success_count': success_count,
                'failure_count': failure_count
            }

        except Exception as e:
            self.logger.error(f"Error getting audit summary: {e}")
            return {
                'total_entries': 0,
                'first_entry': None,
                'last_entry': None,
                'success_count': 0,
                'failure_count': 0
            }


# Global instance for easy access
audit_trail = AuditTrailProcessor()