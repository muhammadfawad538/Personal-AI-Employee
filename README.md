# Personal AI Employee (Digital FTE) - Bronze & Silver Tier Implementation

This project implements a Personal AI Employee system following the perception → reasoning → action architecture using file-based workflows with Obsidian as the memory system.

## Architecture Overview

The system consists of three main layers:

1. **Perception Layer (Watchers)**: Monitors external sources (email, file system, etc.) and creates action files in `/Needs_Action`
2. **Reasoning Layer (Claude Code)**: Processes action files from the Obsidian vault
3. **Action Layer (MCP Servers)**: Performs external actions (sending emails, posting on social media, etc.)

## Project Structure

```
digitalfte-speckit/
├── watchers/                 # Perception layer - monitors external sources
│   ├── base_watcher.py       # Base class for all watchers
│   ├── filesystem_watcher.py # File system monitoring
│   └── gmail_watcher.py      # Gmail monitoring
├── mcp_servers/              # Action layer - performs external actions
│   ├── base_mcp_server.py    # Base class for all MCP servers
│   ├── email_mcp_server.py   # Email sending functionality
│   └── social_media_mcp_server.py # Social media posting
├── processors/               # Core processing components
│   ├── approval_processor.py # Human-in-the-loop approval workflows
│   └── audit_trail.py        # Comprehensive action logging
├── scripts/                  # Utility scripts
│   ├── initialize_vault.py   # Initialize Obsidian vault structure
│   ├── run_watchers.py       # Orchestrator for watcher processes
│   ├── run_mcp_servers.py    # Orchestrator for MCP server processes
│   └── utils.py              # Shared utility functions
├── vault/                    # Obsidian vault (created during initialization)
│   ├── Dashboard.md          # Real-time system metrics
│   ├── Company_Handbook.md   # AI employee rules of engagement
│   ├── Inbox/                # Incoming items
│   ├── Needs_Action/         # Items requiring processing
│   └── Done/                 # Completed items
├── specs/                    # Feature specifications and plans
│   └── 1-bronze-tier/        # Bronze tier specifications
├── config.json               # System configuration
├── requirements.txt          # Python dependencies
└── CLAUDE.md                 # Claude Code rules and instructions
```

## Installation

1. Clone the repository
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### 1. Initialize the Vault

First, initialize the Obsidian vault structure:

```bash
python scripts/initialize_vault.py --vault-path ./vault
```

This creates:
- Dashboard.md - Real-time system metrics
- Company_Handbook.md - AI employee rules
- /Inbox, /Needs_Action, /Done directories

### 2. Run Watchers

Start monitoring external sources:

```bash
# For filesystem monitoring
python scripts/run_watchers.py --watcher-type filesystem --monitored-folder ./watched_files

# For Gmail monitoring (requires credentials)
python scripts/run_watchers.py --watcher-type gmail --credentials-file credentials.json

# For multi-channel monitoring (using config file)
python scripts/run_watchers.py --multi-config config/watchers_config.json
```

### 3. Run MCP Servers

Start action servers:

```bash
# For email server
python scripts/run_mcp_servers.py --server-type email --smtp-server smtp.gmail.com --smtp-port 587 --email-address your-email@gmail.com --password your-app-password

# For social media server (using config file)
python scripts/run_mcp_servers.py --config-file config/mcp_config.json
```

### 4. System Operation

The system works as follows:
1. Watchers detect events and create markdown files in `/Needs_Action`
2. Claude Code processes these files according to the rules in `/Company_Handbook.md`
3. MCP servers perform actions based on completed plans
4. Files are moved to `/Done` when completed
5. Dashboard is updated with metrics

## Configuration

The system can be configured using `config.json`:

```json
{
  "vault_path": "./vault",
  "watchers": {
    "filesystem": {
      "enabled": true,
      "monitored_folder": "./watched_files",
      "check_interval": 30,
      "recursive": false
    }
  },
  "logging": {
    "level": "INFO",
    "file": "logs/digitalfte.log",
    "console": true
  },
  "security": {
    "secrets_location": "environment_variables",
    "vault_encryption": false
  }
}
```

## Key Features

- **Local-First Architecture**: All sensitive data remains local in the Obsidian vault
- **Human-in-the-Loop**: Critical actions require human approval
- **File-Based Workflows**: State is tracked through file system operations
- **Audit Trail**: Complete logging of all system actions
- **Extensible Design**: Easy to add new watchers and MCP servers
- **Safety Controls**: Built-in approval workflows for sensitive operations

## Security & Privacy

- All sensitive data stored locally in Obsidian vault
- No cloud dependencies for core functionality
- Human approval required for sensitive actions
- Complete audit trail for all operations
- Credentials stored separately from vault content

## Troubleshooting

If you encounter issues:
1. Check that the vault structure is properly initialized
2. Verify that watcher and MCP server configurations are correct
3. Review logs for error messages
4. Ensure proper file permissions for monitored directories