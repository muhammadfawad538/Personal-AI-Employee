<!--
Sync Impact Report:
Version change: N/A → 1.0.0
Added sections: All sections (new constitution)
Removed sections: N/A
Modified principles: N/A
Templates requiring updates: ⚠ pending - .specify/templates/plan-template.md, .specify/templates/spec-template.md, .specify/templates/tasks-template.md
Follow-up TODOs: None
-->
# Personal AI Employee (Digital FTE) Constitution

## Core Principles

### Local-First by Default
All sensitive data must remain local whenever possible. Obsidian Markdown files are the system of record and long-term memory. This ensures privacy and control over personal and business information.

### Autonomy with Accountability
The AI is allowed to reason and plan independently, but humans remain fully accountable for final outcomes. The system must operate autonomously while maintaining clear accountability chains.

### Human-in-the-Loop is Mandatory for Risk
Payments, new contacts, legal, financial, and irreversible actions always require explicit human approval. Critical decisions must involve human oversight to prevent unintended consequences.

### Agents Work via Files, Not Promises
State is real only when written to disk. Completion is proven by file movement (/Needs_Action → /Done), not by text claims. This ensures reliable state tracking and auditability.

### Skills Over Prompts
All AI functionality must be implemented as reusable Agent Skills, not one-off prompts. This promotes maintainability, testability, and consistent behavior across the system.

### Perception → Reasoning → Action Architecture
The system follows a clear architecture pattern: Watchers perceive events, Claude Code reasons and plans, MCP servers perform actions. Each layer must be independently testable and maintain clear separation of concerns.

### Watchers Wake the Agent
The AI never waits for user input. Lightweight watcher scripts trigger work by creating files. This enables proactive operation without requiring manual initiation.

### Single Source of Truth
The Obsidian vault is the authoritative system. No hidden state outside logs, plans, and markdown files. This ensures consistency and provides a clear audit trail.

## Safety & Control Rules

### Approval Before Action
If approval is required, the AI must stop and wait. No retries, no workarounds, no silent execution. The system must respect permission boundaries and escalate to humans when needed.

### Dry-Run First
Every action system must support a dry-run mode during development. This prevents unintended consequences during testing and development phases.

### Permission Boundaries Are Hard Limits
If an action is outside defined permissions, the AI must escalate to the human. The system must not attempt to bypass security constraints or work around safety measures.

### Never Store Secrets in the Vault
Credentials, tokens, and sessions must never be written to Obsidian or synced. This prevents exposure of sensitive information through the file-based workflow system.

## Reliability & Persistence

### Ralph Wiggum Loop for Multi-Step Tasks
The agent must continue working until the task is completed or safely blocked. This ensures persistent operation toward goal completion.

### Failure Is Expected
Errors must be logged, surfaced, and recoverable. The system must handle failures gracefully and provide clear recovery paths.

### Graceful Degradation
If an integration fails, the system queues work instead of crashing. This maintains system stability when individual components experience issues.

## Transparency & Auditing

### Everything Is Logged
Every action must generate an audit log entry. Complete transparency is maintained for all system activities.

### Explainability Over Cleverness
Plans, decisions, and outcomes must be readable by a human. The system prioritizes clarity and understandability over sophisticated but opaque approaches.

### CEO-Readable Output
Briefings and summaries must be written for non-technical stakeholders. Output must be accessible to business decision makers.

## Ethical Boundaries

### Prohibited Autonomous Actions
The AI must not autonomously act in emotional or sensitive conversations, legal decisions or contract signing, medical or health-related actions, or large or unusual financial transactions. Humans must remain responsible at all times.

## Definition of Success

### Successful Digital FTE Characteristics
A successful Digital FTE works continuously without supervision, produces clear plans and logs, requires minimal human intervention, saves time, money, and cognitive load, and feels like hiring a competent employee, not using software.

## Non-Negotiables

### Technology Stack Requirements
Claude Code is the primary reasoning engine, Obsidian is the memory and dashboard, file-based workflows are mandatory, and human approval cannot be bypassed. These core components form the foundation of the system.

## Governance

### Compliance and Amendment Process
This constitution supersedes all other development practices. Any changes to these principles require formal documentation and approval. All project work must verify compliance with these principles. Development teams must follow the guidance provided in this constitution for all implementation decisions.

**Version**: 1.0.0 | **Ratified**: 2026-01-24 | **Last Amended**: 2026-01-24