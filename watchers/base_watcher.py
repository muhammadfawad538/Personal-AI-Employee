"""
Base watcher class for the Personal AI Employee (Digital FTE) project.

This class provides the foundational structure for all watcher implementations,
following the observer pattern to monitor various inputs and create actionable
files for Claude Code processing.
"""

import time
import logging
from pathlib import Path
from abc import ABC, abstractmethod
from datetime import datetime


class BaseWatcher(ABC):
    """
    Abstract base class for all watcher implementations.

    Watchers are responsible for monitoring external sources and creating
    action files in the /Needs_Action folder when relevant events occur.
    """

    def __init__(self, vault_path: str, check_interval: int = 60, channel_type: str = "generic"):
        """
        Initialize the base watcher.

        Args:
            vault_path: Path to the Obsidian vault directory
            check_interval: Time in seconds between checks for updates
            channel_type: Type of channel this watcher monitors (e.g., 'gmail', 'whatsapp', 'file_system')
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.inbox = self.vault_path / 'Inbox'
        self.done = self.vault_path / 'Done'
        self.check_interval = check_interval
        self.channel_type = channel_type

        # Create necessary directories if they don't exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.inbox.mkdir(parents=True, exist_ok=True)
        self.done.mkdir(parents=True, exist_ok=True)

        # Set up logging
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.INFO)

        # Create console handler if none exists
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)

    def get_channel_info(self) -> dict:
        """
        Get information about this watcher's channel.

        Returns:
            Dictionary with channel information
        """
        return {
            'type': self.channel_type,
            'status': 'active',
            'last_checked': datetime.now().isoformat(),
            'credentials': 'secure_ref_placeholder'  # In practice, this would reference secure storage
        }

    @abstractmethod
    def check_for_updates(self) -> list:
        """
        Check for new items that require processing.

        Returns:
            List of new items to process
        """
        pass

    @abstractmethod
    def create_action_file(self, item) -> Path:
        """
        Create an action file in the Needs_Action folder.

        Args:
            item: The item that needs action

        Returns:
            Path to the created action file
        """
        pass

    def run(self):
        """
        Main run loop for the watcher.

        Continuously checks for updates and creates action files as needed.
        """
        self.logger.info(f'Starting {self.__class__.__name__}')
        while True:
            try:
                items = self.check_for_updates()
                for item in items:
                    action_file = self.create_action_file(item)
                    self.logger.info(f'Created action file: {action_file}')
            except Exception as e:
                self.logger.error(f'Error in {self.__class__.__name__}: {e}')

            # Wait before next check
            time.sleep(self.check_interval)