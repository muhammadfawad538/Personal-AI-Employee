# Data Model: Bronze Tier - Personal AI Employee Foundation

**Feature**: Bronze Tier Implementation
**Date**: 2026-01-24

## Entities

### Obsidian Vault
- **Description**: Central repository containing all AI memory and state
- **Location**: Local file system directory
- **Format**: Markdown files organized in folders
- **Relationships**: Contains all other vault entities

### Dashboard.md
- **Description**: Real-time summary of key metrics and status
- **Fields**:
  - `last_updated`: Timestamp of last update
  - `active_tasks`: Count of items in /Needs_Action
  - `completed_today`: Count of items moved to /Done today
  - `recent_activity`: Log of recent actions
- **Validation**: Must be updated whenever tasks are processed

### Company_Handbook.md
- **Description**: Rules of engagement and instructions for the AI employee
- **Fields**:
  - `rules`: List of operational rules
  - `priorities`: Business priority guidelines
  - `contact_info`: Approved contact information
  - `approval_thresholds`: Limits requiring human approval
- **Validation**: Should contain at least basic rules for AI operation

### Action Files
- **Description**: Markdown files created by watchers that trigger AI processing
- **Fields**:
  - `type`: Type of action (email, file_drop, etc.)
  - `created`: Timestamp of creation
  - `status`: Current status (pending, in_progress, completed)
  - `priority`: Priority level (high, medium, low)
  - `content`: Main content requiring processing
- **Validation**: Must have valid type and status fields

### Workflow Folders
- **Inbox/**: Incoming items awaiting categorization
- **Needs_Action/**: Items requiring AI processing
- **Done/**: Completed items
- **Relationships**: Items flow from Inbox → Needs_Action → Done

## State Transitions

### Action File Lifecycle
1. **Created**: Watcher creates file in /Needs_Action with `status: pending`
2. **Processing**: Claude Code picks up file, changes `status: in_progress`
3. **Completed**: Claude Code processes file, moves to /Done, sets `status: completed`

### Dashboard Updates
1. **On Action Creation**: Increment `active_tasks` counter
2. **On Action Completion**: Move file to /Done, decrement `active_tasks`, increment `completed_today`
3. **Periodic**: Update `last_updated` timestamp

## File Formats

### Action File Template
```yaml
---
type: file_drop
original_name: "incoming_document.pdf"
size: 123456
priority: high
status: pending
created: 2026-01-24T10:30:00Z
---
```

### Dashboard Template
```markdown
# Dashboard

Last Updated: 2026-01-24 10:30:00

## Active Tasks
- 3 items in /Needs_Action

## Today's Activity
- 12 items completed
- 0 errors reported

## Recent Activity
- [2026-01-24 10:25] File processed: report.pdf
- [2026-01-24 10:15] Email received: invoice from vendor
- [2026-01-24 10:05] Task completed: schedule meeting
```