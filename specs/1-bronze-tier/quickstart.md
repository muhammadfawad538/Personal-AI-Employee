# Quickstart Guide: Bronze Tier - Personal AI Employee Foundation

**Feature**: Bronze Tier Implementation
**Date**: 2026-01-24

## Overview

This guide walks you through setting up the foundation of your Personal AI Employee, including the Obsidian vault structure and file system watcher.

## Prerequisites

- Python 3.13 or higher
- Claude Code installed and configured
- Obsidian installed (v1.10.6+ recommended)
- Git (for version control)

## Installation Steps

### 1. Clone or Initialize Your Repository

```bash
# If starting fresh
mkdir ai-employee-vault
cd ai-employee-vault
git init
```

### 2. Initialize the Vault Structure

Run the initialization script to create the basic vault structure:

```bash
python scripts/initialize_vault.py
```

This creates:
- `Dashboard.md` - Your AI employee's dashboard
- `Company_Handbook.md` - Rules of engagement
- `/Inbox` folder - Incoming items
- `/Needs_Action` folder - Items requiring processing
- `/Done` folder - Completed items

### 3. Configure the File System Watcher

1. Create a folder that the watcher will monitor (e.g., `~/Documents/AI_Drops`)
2. Update the watcher configuration in `watchers/config.json` to point to your monitored folder
3. Install required dependencies:

```bash
pip install watchdog
```

### 4. Start the File System Watcher

```bash
python watchers/filesystem_watcher.py
```

The watcher will now monitor your designated folder and create action files in `/Needs_Action` when new files are detected.

### 5. Test the System

1. Place a test file in your monitored folder
2. Observe that a corresponding `.md` file appears in `/Needs_Action`
3. Process the file by moving it to `/Done` (manually for testing)
4. Check that `Dashboard.md` updates with the activity

## Expected Output

After successful setup:

- Vault structure with all required folders and files
- File system watcher running and detecting new files
- Action files created in `/Needs_Action` when files are detected
- Dashboard updated with activity

## Next Steps

1. Integrate Claude Code to automatically process files in `/Needs_Action`
2. Set up additional watchers (Gmail, WhatsApp) in future tiers
3. Configure MCP servers for automated actions in future tiers

## Troubleshooting

- If watcher doesn't detect files: Check folder permissions and path configuration
- If vault files aren't created: Verify Python script execution and file permissions
- If Claude Code can't access vault: Ensure Claude Code is pointed at the vault directory