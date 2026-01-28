# Quick Start Guide - Personal AI Employee (Digital FTE)

## Getting Started

Follow these steps to get your Personal AI Employee up and running quickly:

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Initialize the Vault

Create the Obsidian vault structure:

```bash
python scripts/initialize_vault.py --vault-path ./vault
```

This creates:
- Dashboard.md (system metrics)
- Company_Handbook.md (AI rules)
- Folder structure (/Inbox, /Needs_Action, /Done)

### Step 3: Configure Your System

Review and customize `config.json`:

```json
{
  "vault_path": "./vault",
  "watchers": {
    "filesystem": {
      "enabled": true,
      "monitored_folder": "./watched_files",
      "check_interval": 30
    }
  }
}
```

### Step 4: Start Monitoring

For basic file system monitoring:

```bash
mkdir watched_files  # Create the monitored directory
python scripts/run_watchers.py --watcher-type filesystem --monitored-folder ./watched_files
```

Keep this running in a separate terminal.

### Step 5: Test the System

Drop a file into the `./watched_files` directory and watch as:
1. A new action file is created in `./vault/Needs_Action/`
2. The Dashboard.md updates with new metrics
3. You can manually process the action file

## Basic Workflow

1. **External Event**: Something happens (file dropped, email received)
2. **Watcher Detection**: Watcher creates an action file in `/Needs_Action`
3. **Claude Processing**: Claude Code processes the action file
4. **Action Execution**: MCP servers perform external actions if needed
5. **Completion**: File moved to `/Done`, Dashboard updated

## Running MCP Servers

To enable actions like sending emails:

```bash
# Email MCP Server
python scripts/run_mcp_servers.py --server-type email \
  --smtp-server smtp.gmail.com \
  --smtp-port 587 \
  --email-address your-email@gmail.com \
  --password your-app-password
```

## Configuration Options

- Customize `Company_Handbook.md` with your business rules
- Modify approval thresholds in the handbook
- Adjust monitoring intervals in config
- Add multiple watchers for different channels

## Next Steps

Once your basic system is running:
1. Set up Gmail watcher with proper OAuth credentials
2. Configure social media MCP servers
3. Define custom approval rules
4. Create automated processing rules