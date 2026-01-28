# Implementation Plan: Silver Tier - Enhanced AI Employee Capabilities

**Branch**: `2-silver-tier` | **Date**: 2026-01-25 | **Spec**: [specs/2-silver-tier/spec.md](../specs/2-silver-tier/spec.md)
**Input**: Feature specification from `/specs/[###-feature-name]/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implementation of the Silver tier for the Personal AI Employee, expanding on the Bronze tier foundation with multi-channel watchers (Gmail, WhatsApp), Claude Code reasoning loops with Plan.md generation, MCP server for external actions, and human-in-the-loop approval workflows. This completes the perception → reasoning → action architecture while maintaining safety controls through approval mechanisms.

## Technical Context

**Language/Version**: Python 3.13+ (for watchers and MCP servers), Claude Code (for reasoning), Markdown (for vault)
**Primary Dependencies**: Obsidian, Claude Code, Python libraries (google-api-python-client for Gmail, whatsapp-web.js for WhatsApp, aiohttp for MCP servers)
**Storage**: File-based (Obsidian vault with markdown files), OAuth tokens stored securely
**Testing**: Manual verification of multi-channel watcher functionality, Plan.md generation, MCP server actions, and approval workflows
**Target Platform**: Cross-platform (Windows, Mac, Linux)
**Project Type**: File-based system integration with external API connections
**Performance Goals**: Sub-minute response to incoming events, 98% success rate for external actions
**Constraints**: Local-first architecture, human approval required for sensitive operations, OAuth security for external services
**Scale/Scope**: Single user AI employee, local vault storage with external service integrations

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- ✅ **Local-First by Default**: All data stored in local Obsidian vault, external service tokens kept secure separately
- ✅ **Agents Work via Files, Not Promises**: State managed through file system operations (/Needs_Action → /Done)
- ✅ **Skills Over Prompts**: Watcher functionality and MCP server actions implemented as reusable components
- ✅ **Perception → Reasoning → Action Architecture**: Multi-channel watchers (perception) → Claude Code (reasoning) → MCP servers (action)
- ✅ **Single Source of Truth**: Obsidian vault serves as authoritative system
- ✅ **Never Store Secrets in the Vault**: Credentials kept in environment variables/separate secure storage
- ✅ **Human-in-the-Looop is Mandatory for Risk**: Approval workflows implemented for sensitive operations
- ✅ **Failure Is Expected**: Error handling implemented for external service outages and API rate limits
- ✅ **Approval Before Action**: System pauses for human confirmation on sensitive operations
- ✅ **Permission Boundaries Are Hard Limits**: MCP server actions restricted by approval workflow

## Project Structure

### Documentation (this feature)

```text
specs/2-silver-tier/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
watchers/
├── base_watcher.py          # Base class for all watchers
├── gmail_watcher.py         # Gmail monitoring implementation
├── whatsapp_watcher.py      # WhatsApp monitoring implementation
└── filesystem_watcher.py    # File system monitoring implementation (from Bronze tier)

mcp_servers/
├── base_mcp_server.py       # Base class for MCP server implementations
├── email_mcp_server.py      # Email sending functionality
├── social_media_mcp_server.py # Social media posting functionality
└── api_connector_mcp_server.py # Generic API connector

processors/
├── plan_generator.py        # Claude Code integration for Plan.md generation
├── approval_processor.py    # Human-in-the-loop approval workflows
└── audit_trail.py           # Comprehensive action logging

vault/
├── Dashboard.md             # Real-time summary of metrics
├── Company_Handbook.md      # Rules of engagement for AI
├── Inbox/                   # Incoming items
├── Needs_Action/            # Items requiring processing
├── Plan.md                  # Generated plans for complex tasks
├── Approval_Queue/          # Actions requiring human approval
└── Done/                    # Completed items

scripts/
├── initialize_vault.py      # Script to create vault structure
├── run_watchers.py          # Orchestrator for watcher processes
├── run_mcp_servers.py       # Orchestrator for MCP server processes
└── process_approvals.py     # Human approval workflow handler
```

**Structure Decision**: Selected file-based system integration structure with dedicated directories for watchers, MCP servers, processors, vault files, and orchestration scripts. This follows the local-first principle and separates concerns between perception (watchers), action (MCP servers), reasoning (processors), memory (vault), and orchestration (scripts).

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| N/A | N/A | N/A |