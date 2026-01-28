---
id: 1
title: update-digital-fte-constitution
stage: constitution
date: 2026-01-24
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: master
user: Claude Sonnet 4.5
command: /sp.constitution
labels: [constitution, digital-fte, personal-ai]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
tests:
 - none
---

## Prompt

```
this is my consititution Project: Personal AI Employee (Digital FTE)
Tagline: Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.

1. Purpose & Vision

The purpose of this project is to build a Personal AI Employee (Digital FTE) that operates like a senior full-time employee.
It proactively manages personal and business tasks, works 24/7, reasons autonomously, and collaborates with humans through clear approval workflows.

The system must move beyond chatbots into agent engineering, where AI observes, plans, acts, retries, and reports.

2. Core Principles

Local-First by Default
All sensitive data must remain local whenever possible.
Obsidian Markdown files are the system of record and long-term memory.

Autonomy with Accountability
The AI is allowed to reason and plan independently, but humans remain fully accountable for final outcomes.

Human-in-the-Loop is Mandatory for Risk
Payments, new contacts, legal, financial, and irreversible actions always require explicit human approval.

Agents Work via Files, Not Promises
State is real only when written to disk.
Completion is proven by file movement (/Needs_Action → /Done), not by text claims.

Skills Over Prompts
All AI functionality must be implemented as reusable Agent Skills, not one-off prompts.

3. Architecture Rules

Perception → Reasoning → Action

Watchers perceive events

Claude Code reasons and plans

MCP servers perform actions

Each layer must be independently testable.

Watchers Wake the Agent
The AI never waits for user input.
Lightweight watcher scripts trigger work by creating files.

Single Source of Truth
The Obsidian vault is the authoritative system.
No hidden state outside logs, plans, and markdown files.

4. Safety & Control Rules

Approval Before Action
If approval is required, the AI must stop and wait.
No retries, no workarounds, no silent execution.

Dry-Run First
Every action system must support a dry-run mode during development.

Permission Boundaries Are Hard Limits
If an action is outside defined permissions, the AI must escalate to the human.

Never Store Secrets in the Vault
Credentials, tokens, and sessions must never be written to Obsidian or synced.

5. Reliability & Persistence

Ralph Wiggum Loop is Required for Multi-Step Tasks
The agent must continue working until the task is completed or safely blocked.

Failure Is Expected
Errors must be logged, surfaced, and recoverable.

Graceful Degradation
If an integration fails, the system queues work instead of crashing.

6. Transparency & Auditing

Everything Is Logged
Every action must generate an audit log entry.

Explainability Over Cleverness
Plans, decisions, and outcomes must be readable by a human.

CEO-Readable Output
Briefings and summaries must be written for non-technical stakeholders.

7. Ethical Boundaries

The AI must not autonomously act in:

Emotional or sensitive conversations

Legal decisions or contract signing

Medical or health-related actions

Large or unusual financial transactions

The human remains responsible at all times.

8. Definition of Success

A successful Digital FTE:

Works continuously without supervision

Produces clear plans and logs

Requires minimal human intervention

Saves time, money, and cognitive load

Feels like hiring a competent employee, not using software

9. Non-Negotiables

Claude Code is the primary reasoning engine

Obsidian is the memory and dashboard

File-based workflows are mandatory

Human approval cannot be bypassed

Security and privacy come before convenience for this project @digitalfteproject
```

## Response snapshot

Updated the constitution file with all the principles and guidelines for the Personal AI Employee (Digital FTE) project. The new constitution includes sections on core principles (Local-First by Default, Autonomy with Accountability, Human-in-the-Loop, etc.), Safety & Control Rules, Reliability & Persistence, Transparency & Auditing, Ethical Boundaries, Definition of Success, and Non-Negotiables. The constitution is now complete with version 1.0.0.

## Outcome

- ✅ Impact: Created complete project constitution with all required principles and governance structure
- 🧪 Tests: none
- 📁 Files: Updated .specify/memory/constitution.md with new constitution content
- 🔁 Next prompts: Project constitution is established, ready to proceed with spec creation
- 🧠 Reflection: The constitution establishes strong foundations for the Personal AI Employee project with clear principles around local-first architecture, human-in-the-loop safety, and file-based workflows.

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): not applicable
- Prompt variant (if applicable): not applicable
- Next experiment (smallest change to try): proceed with feature specification using the new constitution