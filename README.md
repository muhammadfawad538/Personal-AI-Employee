# Personal AI Employee (Digital FTE) - Bronze, Silver & Golden Tier Implementation

This project implements a Personal AI Employee system following the perception → reasoning → action architecture using file-based workflows with Obsidian as the memory system. The system now includes Bronze, Silver, and Golden Tier features with advanced cross-domain integration capabilities.

## Bronze Tier - File Processing System
- Automated file monitoring and processing
- Files placed in `vault/Needs_Action` are automatically processed
- Processed files are moved to `vault/Done` folder
- Simple, reliable file-based workflow

## Silver Tier - Enhanced AI Capabilities
- Multi-channel watchers (File System, Gmail, WhatsApp)
- Claude Code reasoning loops with Plan.md generation
- MCP servers for external actions (Email, Social Media)
- Human-in-the-loop approval workflows
- Complex task analysis and planning

## Golden Tier - Cross-Domain Integration
- Advanced querying and analysis across multiple data domains
- Unified dashboard for insights visualization
- Data governance and security controls
- Granular access management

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
│   ├── 1-bronze-tier/        # Bronze tier specifications
│   ├── 2-silver-tier/        # Silver tier specifications
│   └── 1-golden-tier-cross-domain/ # Golden tier cross-domain integration specifications
├── src/                      # Source code for cross-domain integration
│   ├── models/               # Data models
│   ├── services/             # Business logic services
│   ├── controllers/          # API controllers
│   ├── middleware/           # Request processing middleware
│   ├── utils/                # Utility functions
│   └── types/                # Type definitions
├── client/                   # Frontend React application
│   ├── src/
│   │   ├── components/       # React UI components
│   │   ├── services/         # API client and services
│   │   ├── hooks/            # Custom React hooks
│   │   └── types/            # TypeScript type definitions
│   └── public/               # Static assets
├── api/                      # API route definitions
│   ├── cross-domain/         # Cross-domain query routes
│   ├── dashboard/            # Dashboard routes
│   └── governance/           # Governance and access control routes
├── config/                   # Configuration files
│   └── database.ts           # Database configuration
├── tests/                    # Test files
│   ├── unit/                 # Unit tests
│   ├── integration/          # Integration tests
│   ├── contract/             # API contract tests
│   └── e2e/                  # End-to-end tests
├── Dockerfile                # Container configuration
├── docker-compose.yml        # Multi-container configuration
├── package.json              # Node.js dependencies and scripts
├── tsconfig.json             # TypeScript configuration
├── .env                      # Environment variables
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

### Important Usage Notes

**To Prevent Duplicates:**
- Only run ONE instance of `continuous_auto_processor.py` at a time
- Stop any running processors before starting a new one (Ctrl+C to stop)
- Don't place files in `watched_files` folder if you don't want continuous processing

**File Requirements:**
- Only `.md` (Markdown) files are processed by the system
- Files must have proper frontmatter (YAML headers between `---`)
- Text files (.txt) will be ignored by the system

**Processing Flow:**
- Simple tasks → Move to `/Done` folder
- Complex tasks → Generate Plan in `/Plans` folder
- Sensitive tasks (payments, contracts, approvals) → Move to `/Approval_Queue` folder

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
- **Cross-Domain Integration**: Golden Tier enables querying and analyzing data across personal and business domains
- **Unified Dashboard**: Visualize insights from multiple domains in a single interface
- **Data Governance**: Enforce security, privacy, and compliance policies across domains
- **Granular Access Control**: Role-based permissions with approval workflows for sensitive data

## Silver Tier: Enhanced Automation

The Silver Tier implements advanced automation with human oversight capabilities:

- **Plan Generation**: Automatically generates structured Plan.md files for complex tasks that require detailed breakdowns
- **Approval Workflows**: Creates approval requests for sensitive operations requiring human review
- **Audit Trail**: Maintains logs of all actions taken by the system

### Running the Auto-Processor

The Silver Tier components are managed by the auto-processor which needs to be run to process files:

1. **Manual Processing**: Run `python simple_auto_processor.py` to process all current files in Needs_Action
2. **Continuous Monitoring**: Run `python continuous_auto_processor.py` to continuously monitor and process files

### How File Routing Works

Files in the `Needs_Action` folder are automatically processed according to these rules:

1. **Approval Required**: Files containing sensitive operations (payments over thresholds, vendor relationships, legal matters, etc.) are moved to the `Approval_Queue` folder
2. **Planning Required**: Complex tasks requiring detailed steps are moved to the `Plans` folder with generated Plan.md files
3. **Simple Tasks**: Simple tasks are processed and moved to the `Done` folder
4. **Original Files**: All original files from `Needs_Action` are moved to `Done` after processing

### Approval Process

To approve or reject files in the `Approval_Queue` folder:

1. Open the approval request file (named `REQ_YYYYMMDD_HHMMSS_original_filename.md`)
2. Locate the "Action Required" section at the bottom
3. To approve: Change `- [ ] Approve` to `- [x] Approve`
4. To reject: Change `- [ ] Reject` to `- [x] Reject`
5. To request more info: Change `- [ ] Need more information` to `- [x] Need more information`
6. Save the file to trigger the system response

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