# Implementation Plan: Bronze Tier - Personal AI Employee Foundation

**Branch**: `1-bronze-tier` | **Date**: 2026-01-24 | **Spec**: [specs/1-bronze-tier/spec.md](../specs/1-bronze-tier/spec.md)
**Input**: Feature specification from `/specs/[###-feature-name]/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implementation of the foundational Bronze tier for the Personal AI Employee, focusing on establishing the Obsidian vault structure with Dashboard.md and Company_Handbook.md, implementing a single watcher script (Gmail or file system), and enabling Claude Code integration with the vault for reading and writing operations. This creates the core architecture following the perception → reasoning → action pattern with file-based workflows.

## Technical Context

**Language/Version**: Python 3.13+ (for watchers), Claude Code (for reasoning), Markdown (for vault)
**Primary Dependencies**: Obsidian, Claude Code, Python libraries (google-api-python-client for Gmail, watchdog for file system)
**Storage**: File-based (Obsidian vault with markdown files)
**Testing**: Manual verification of vault structure, watcher functionality, and Claude Code integration
**Target Platform**: Cross-platform (Windows, Mac, Linux)
**Project Type**: File-based system integration
**Performance Goals**: Vault initialization under 5 minutes, watcher response time under 2 minutes
**Constraints**: Local-first architecture, file-based state management, human-in-the-loop for sensitive actions
**Scale/Scope**: Single user AI employee, local vault storage

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- ✅ **Local-First by Default**: All data stored in local Obsidian vault, no cloud dependency
- ✅ **Agents Work via Files, Not Promises**: State managed through file system operations (/Needs_Action → /Done)
- ✅ **Skills Over Prompts**: Will implement watcher functionality as reusable components
- ✅ **Perception → Reasoning → Action Architecture**: Watchers (perception) → Claude Code (reasoning) → MCP servers (action)
- ✅ **Single Source of Truth**: Obsidian vault serves as authoritative system
- ✅ **Never Store Secrets in the Vault**: Credentials kept in environment variables/separate secure storage
- ✅ **Human-in-the-Loop is Mandatory for Risk**: Will establish approval workflows as needed in later tiers
- ✅ **Failure Is Expected**: Will implement error handling for watcher and vault operations

## Project Structure

### Documentation (this feature)

```text
specs/1-bronze-tier/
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
├── filesystem_watcher.py    # File system monitoring implementation
└── whatsapp_watcher.py      # WhatsApp monitoring implementation (optional)

vault/
├── Dashboard.md             # Real-time summary of metrics
├── Company_Handbook.md      # Rules of engagement for AI
├── Inbox/                   # Incoming items
├── Needs_Action/            # Items requiring processing
└── Done/                    # Completed items

scripts/
├── initialize_vault.py      # Script to create vault structure
└── run_watchers.py          # Orchestrator for watcher processes
```

**Structure Decision**: Selected file-based system integration structure with dedicated directories for watchers, vault files, and initialization scripts. This follows the local-first principle and separates concerns between perception (watchers), memory (vault), and orchestration (scripts).

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| N/A | N/A | N/A |