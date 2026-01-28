"""
Base MCP server class for the Personal AI Employee (Digital FTE) project.

This class provides the foundational structure for all MCP server implementations,
which perform external actions on behalf of the AI employee.
"""

import time
import logging
from pathlib import Path
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, Any, Optional


class BaseMCP(ABC):
    """
    Abstract base class for all MCP server implementations.

    MCP servers are responsible for performing external actions on behalf of the AI employee,
    such as sending emails, posting on social media, or interacting with external APIs.
    """

    def __init__(self, name: str, capabilities: list, credentials: Optional[dict] = None):
        """
        Initialize the base MCP server.

        Args:
            name: Name of the MCP server (e.g., 'email', 'social_media', 'api_connector')
            capabilities: List of actions the server can perform
            credentials: Secure reference to external service credentials
        """
        self.name = name
        self.capabilities = capabilities
        self.credentials = credentials or {}
        self.status = 'active'
        self.last_action = None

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

    def get_server_info(self) -> dict:
        """
        Get information about this MCP server.

        Returns:
            Dictionary with server information
        """
        return {
            'name': self.name,
            'status': self.status,
            'capabilities': self.capabilities,
            'credentials': 'secure_ref_placeholder',  # In practice, this would reference secure storage
            'last_action': self.last_action
        }

    @abstractmethod
    def execute_action(self, action_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute an action based on the provided action data.

        Args:
            action_data: Dictionary containing action details

        Returns:
            Dictionary with action execution results
        """
        pass

    def update_status(self, new_status: str):
        """
        Update the server status.

        Args:
            new_status: New status for the server ('active', 'paused', 'error')
        """
        self.status = new_status
        self.logger.info(f"MCP server {self.name} status updated to {new_status}")

    def log_action_execution(self, action_type: str, result: str, details: str = ""):
        """
        Log an action execution.

        Args:
            action_type: Type of action executed
            result: Result of the action ('success', 'partial_success', 'failure')
            details: Additional details about the action
        """
        self.last_action = {
            'timestamp': datetime.now().isoformat(),
            'action_type': action_type,
            'result': result,
            'details': details
        }
        self.logger.info(f"Action '{action_type}' completed with result: {result}")