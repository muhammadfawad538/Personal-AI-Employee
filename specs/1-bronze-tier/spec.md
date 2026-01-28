# Feature Specification: Bronze Tier - Personal AI Employee Foundation

**Feature Branch**: `1-bronze-tier`
**Created**: 2026-01-24
**Status**: Draft
**Input**: User description: "write specification now only for Bronze tier of my this project"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Obsidian Vault Setup with Dashboard and Company Handbook (Priority: P1)

A user wants to set up the foundation of their Personal AI Employee by creating an Obsidian vault with a Dashboard.md and Company_Handbook.md. The user should be able to initialize the vault structure with essential files that will serve as the AI's memory and instruction manual.

**Why this priority**: This is the foundational requirement that everything else builds upon. Without the vault structure and basic documentation, the AI cannot function as intended.

**Independent Test**: The user can create the vault structure with Dashboard.md showing key metrics and Company_Handbook.md containing rules of engagement. The system delivers a working foundation for the AI employee.

**Acceptance Scenarios**:

1. **Given** user wants to set up AI employee foundation, **When** user initializes the system, **Then** an Obsidian vault with Dashboard.md and Company_Handbook.md is created
2. **Given** empty workspace, **When** user runs initialization command, **Then** basic folder structure (/Inbox, /Needs_Action, /Done) is created

---

### User Story 2 - Single Watcher Script Implementation (Priority: P1)

A user needs one working Watcher script (either Gmail or file system monitoring) that can detect changes and create actionable files in the /Needs_Action folder. The watcher should be able to monitor a single input source and trigger AI processing.

**Why this priority**: This enables the perception layer of the AI system, allowing it to respond to external events without manual prompting.

**Independent Test**: The watcher script successfully monitors an input source and creates markdown files in the /Needs_Action folder when triggered, demonstrating the ability to wake up the AI employee.

**Acceptance Scenarios**:

1. **Given** Gmail watcher is configured, **When** important email arrives, **Then** a markdown file is created in /Needs_Action folder
2. **Given** file system watcher is running, **When** new file is dropped in monitored folder, **Then** a corresponding action file is created in /Needs_Action folder

---

### User Story 3 - Claude Code Integration with Vault (Priority: P1)

A user needs Claude Code to successfully read from and write to the Obsidian vault. The AI reasoning engine should be able to process files in the vault and create/update markdown files as needed.

**Why this priority**: This implements the reasoning layer of the system, allowing Claude Code to interact with the vault as both memory and GUI.

**Independent Test**: Claude Code can read files from the vault, process them, and write updated files back to the vault, demonstrating the core reasoning capability.

**Acceptance Scenarios**:

1. **Given** files exist in vault, **When** Claude Code processes them, **Then** Claude can read and understand the content
2. **Given** Claude Code has processed information, **When** Claude needs to record results, **Then** Claude can write new markdown files to appropriate vault folders

---

### User Story 4 - Basic Folder Structure Management (Priority: P2)

A user needs the system to maintain proper folder organization with /Inbox, /Needs_Action, and /Done directories. Files should be moved between these folders as they progress through the workflow.

**Why this priority**: This provides the basic workflow mechanism that allows the AI to manage tasks and maintain state.

**Independent Test**: Files can be properly categorized and moved between folders as they transition from incoming to processed state.

**Acceptance Scenarios**:

1. **Given** new action item exists, **When** it's created by watcher, **Then** it appears in /Needs_Action folder
2. **Given** task is completed, **When** AI marks it as done, **Then** it moves to /Done folder

---

### Edge Cases

- What happens when the watcher script encounters an error connecting to the monitored service?
- How does the system handle corrupted or malformed markdown files in the vault?
- What occurs when Claude Code cannot access the vault due to file permissions or disk space issues?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST create an Obsidian vault structure with Dashboard.md and Company_Handbook.md
- **FR-002**: System MUST create basic folder structure including /Inbox, /Needs_Action, and /Done directories
- **FR-003**: User MUST be able to configure at least one Watcher script (Gmail OR file system monitoring)
- **FR-004**: Watcher system MUST create markdown files in /Needs_Action folder when triggered by monitored events
- **FR-005**: Claude Code MUST be able to read from and write to the Obsidian vault
- **FR-006**: System MUST support file movement between vault folders as part of workflow management
- **FR-007**: Company_Handbook.md MUST contain rules of engagement for the AI employee
- **FR-008**: Dashboard.md MUST provide real-time summary of key metrics and status

### Key Entities *(include if feature involves data)*

- **Obsidian Vault**: The central repository containing all AI memory and state, organized in markdown files
- **Watcher Scripts**: Lightweight Python programs that monitor external sources and create action items
- **Action Files**: Markdown files created by watchers that trigger AI processing
- **Workflow Folders**: Organized directories (/Inbox, /Needs_Action, /Done) that manage task lifecycle

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: User can initialize the complete vault structure with Dashboard.md and Company_Handbook.md in under 5 minutes
- **SC-002**: At least one Watcher script successfully creates action files in response to monitored events with 95% reliability
- **SC-003**: Claude Code can read from and write to the vault with 100% success rate during normal operation
- **SC-004**: 90% of action files created by watchers are successfully processed by Claude Code within 10 minutes of creation
- **SC-005**: User can verify that the basic foundation of their AI employee is operational within 30 minutes of setup