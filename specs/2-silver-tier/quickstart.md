# Quickstart Guide: Silver Tier - Enhanced AI Employee Capabilities

**Feature**: Silver Tier Implementation
**Date**: 2026-01-25

## Overview

This guide walks you through setting up the enhanced capabilities of your Personal AI Employee, including multi-channel watchers (Gmail, WhatsApp), Claude Code reasoning loops with Plan.md generation, MCP server for external actions, and human approval workflows.

## Prerequisites

- Bronze tier foundation (completed)
- Python 3.13 or higher
- Claude Code installed and configured
- Obsidian installed (v1.10.6+ recommended)
- Google Workspace account for Gmail integration
- WhatsApp Business Account for WhatsApp integration
- Git (for version control)

## Installation Steps

### 1. Ensure Bronze Tier is Complete

Verify that your Bronze tier is operational:
```bash
# Check that vault structure exists
ls vault/
# Should show: Dashboard.md, Company_Handbook.md, Inbox/, Needs_Action/, Done/

# Test the file system watcher
python scripts/run_watchers.py --watcher-type filesystem --monitored-folder ./test_input --vault-path ./vault --verbose
```

### 2. Install Additional Dependencies

```bash
pip install google-api-python-client google-auth google-auth-oauthlib google-auth-httplib2
pip install requests aiohttp
```

### 3. Configure Gmail Watcher

1. Create a Google Cloud Project and enable the Gmail API
2. Create OAuth 2.0 credentials and download the `credentials.json` file
3. Place the credentials file in the root directory
4. Run the initial authentication:
```bash
python watchers/gmail_watcher.py --setup-oauth --credentials-file credentials.json
```

### 4. Configure WhatsApp Watcher

1. Register for a WhatsApp Business Account
2. Obtain your WhatsApp Business API credentials
3. Add credentials to your environment variables or config file

### 5. Initialize Enhanced Vault Structure

Run the enhanced initialization script to create new Silver tier folders:

```bash
# This creates additional folders needed for Silver tier
mkdir -p vault/Approval_Queue vault/Plans
```

### 6. Start Multi-Channel Watchers

```bash
# Start the orchestrator with multiple watchers
python scripts/run_watchers.py --watcher-type gmail --vault-path ./vault --verbose
# In another terminal, also start:
python scripts/run_watchers.py --watcher-type whatsapp --vault-path ./vault --verbose
# And continue running the file system watcher:
python scripts/run_watchers.py --watcher-type filesystem --monitored-folder ./watched_files --vault-path ./vault --verbose
```

### 7. Configure MCP Servers

1. Set up your MCP server configurations in `config.json`
2. Start the MCP server orchestrator:
```bash
python scripts/run_mcp_servers.py --config config.json --verbose
```

### 8. Test the Complete System

1. Send a test email to your monitored Gmail account
2. Send a test WhatsApp message to your monitored number
3. Place a file in your watched folder
4. Observe that action files appear in `/Needs_Action`
5. Configure Claude Code to process complex action files and generate Plan.md files
6. Watch for approval requests in the `/Approval_Queue` folder when sensitive actions are detected

## Expected Output

After successful setup:

- Multi-channel watchers monitoring Gmail, WhatsApp, and file system
- Action files created in `/Needs_Action` from all channels
- Claude Code generating Plan.md files for complex tasks
- MCP servers executing approved actions
- Approval requests created in `/Approval_Queue` for sensitive operations
- Complete audit trail of all actions

## Next Steps

1. Fine-tune Claude Code prompts for Plan.md generation
2. Configure additional MCP server capabilities
3. Set up approval thresholds in Company_Handbook.md
4. Implement advanced workflows for complex business processes

## Troubleshooting

- If Gmail watcher doesn't connect: Check OAuth credentials and scopes
- If WhatsApp watcher fails: Verify Business API credentials and webhook setup
- If MCP servers don't execute: Check external service credentials and permissions
- If approval workflow doesn't trigger: Verify sensitivity rules in Company_Handbook.md