"""
Utility functions for file operations in the Personal AI Employee (Digital FTE) project.

This module provides common file manipulation functions used across the system,
particularly for managing the Obsidian vault structure and action files.
"""

import os
import json
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
import logging
from datetime import datetime


def read_file_with_frontmatter(file_path: Path) -> tuple[Dict[str, Any], str]:
    """
    Read a markdown file and parse YAML frontmatter if present.

    Args:
        file_path: Path to the markdown file

    Returns:
        Tuple of (frontmatter dict, content string)
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Check if file has YAML frontmatter
    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 3:
            frontmatter_str = parts[1].strip()
            content_str = parts[2].strip()

            try:
                frontmatter = yaml.safe_load(frontmatter_str)
                if frontmatter is None:
                    frontmatter = {}
            except yaml.YAMLError:
                frontmatter = {}

            return frontmatter, content_str

    # No frontmatter found
    return {}, content


def write_file_with_frontmatter(
    file_path: Path,
    frontmatter: Dict[str, Any],
    content: str
) -> None:
    """
    Write a markdown file with YAML frontmatter.

    Args:
        file_path: Path to write the file to
        frontmatter: Dictionary to write as YAML frontmatter
        content: Main content to write after frontmatter
    """
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write('---\n')
        yaml.dump(frontmatter, f, default_flow_style=False, allow_unicode=True)
        f.write('---\n\n')
        f.write(content)


def move_file(src_path: Path, dst_path: Path) -> bool:
    """
    Move a file from source to destination.

    Args:
        src_path: Source file path
        dst_path: Destination file path

    Returns:
        True if successful, False otherwise
    """
    try:
        # Ensure destination directory exists
        dst_path.parent.mkdir(parents=True, exist_ok=True)

        # Move the file
        src_path.rename(dst_path)
        return True
    except Exception as e:
        logging.error(f"Failed to move file {src_path} to {dst_path}: {e}")
        return False


def copy_file(src_path: Path, dst_path: Path) -> bool:
    """
    Copy a file from source to destination.

    Args:
        src_path: Source file path
        dst_path: Destination file path

    Returns:
        True if successful, False otherwise
    """
    try:
        # Ensure destination directory exists
        dst_path.parent.mkdir(parents=True, exist_ok=True)

        # Copy the file
        with open(src_path, 'rb') as src_file:
            with open(dst_path, 'wb') as dst_file:
                dst_file.write(src_file.read())
        return True
    except Exception as e:
        logging.error(f"Failed to copy file {src_path} to {dst_path}: {e}")
        return False


def ensure_directory_exists(dir_path: Path) -> bool:
    """
    Ensure that a directory exists, creating it if necessary.

    Args:
        dir_path: Directory path to ensure exists

    Returns:
        True if directory exists or was created successfully
    """
    try:
        dir_path.mkdir(parents=True, exist_ok=True)
        return True
    except Exception as e:
        logging.error(f"Failed to create directory {dir_path}: {e}")
        return False


def get_files_in_directory(
    dir_path: Path,
    pattern: str = "*",
    recursive: bool = False
) -> list[Path]:
    """
    Get all files in a directory matching a pattern.

    Args:
        dir_path: Directory to search in
        pattern: File pattern to match (e.g., "*.md")
        recursive: Whether to search recursively

    Returns:
        List of matching file paths
    """
    if not dir_path.exists():
        return []

    if recursive:
        return list(dir_path.rglob(pattern))
    else:
        return list(dir_path.glob(pattern))


def update_dashboard_metrics(
    dashboard_path: Path,
    active_tasks: Optional[int] = None,
    completed_today: Optional[int] = None
) -> bool:
    """
    Update dashboard metrics in Dashboard.md file.

    Args:
        dashboard_path: Path to Dashboard.md
        active_tasks: Number of active tasks to update
        completed_today: Number of tasks completed today to update

    Returns:
        True if successful, False otherwise
    """
    try:
        # Read current dashboard content
        if dashboard_path.exists():
            with open(dashboard_path, 'r', encoding='utf-8') as f:
                content = f.read()
        else:
            content = "# Dashboard\n\nLast Updated: \n\n## Active Tasks\n\n## Today's Activity\n\n## Recent Activity\n"

        # Update the content with new metrics
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        updated_content = content.replace(
            "Last Updated: ",
            f"Last Updated: {now}"
        )

        # Update active tasks if provided
        if active_tasks is not None:
            if f"- {active_tasks} items in /Needs_Action" in updated_content:
                # Already has the right number
                pass
            elif "## Active Tasks" in updated_content:
                # Replace or add the active tasks count
                lines = updated_content.split('\n')
                for i, line in enumerate(lines):
                    if line.strip() == "## Active Tasks":
                        # Look for the next non-empty line to replace
                        j = i + 1
                        while j < len(lines) and lines[j].startswith('-'):
                            if '- items in /Needs_Action' in lines[j]:
                                lines[j] = f"- {active_tasks} items in /Needs_Action"
                                break
                            j += 1
                        else:
                            # Add if not found
                            lines.insert(i + 1, f"- {active_tasks} items in /Needs_Action")
                        break
                updated_content = '\n'.join(lines)
            else:
                # Add the section if it doesn't exist
                updated_content += f"\n## Active Tasks\n- {active_tasks} items in /Needs_Action\n"

        # Write updated content back
        with open(dashboard_path, 'w', encoding='utf-8') as f:
            f.write(updated_content)

        return True
    except Exception as e:
        logging.error(f"Failed to update dashboard metrics: {e}")
        return False