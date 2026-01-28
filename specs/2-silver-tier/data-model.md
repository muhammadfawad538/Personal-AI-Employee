# Data Model: Silver Tier - Enhanced AI Employee Capabilities

**Feature**: Silver Tier Implementation
**Date**: 2026-01-25

## Entities

### Watcher Channels
- **Description**: Multiple input sources that feed action items to the system
- **Subtypes**: Gmail, WhatsApp, File System
- **Common Fields**:
  - `type`: Channel type (gmail, whatsapp, file_system)
  - `status`: Current status (active, paused, error)
  - `last_checked`: Timestamp of last check
  - `credentials`: Secure reference to authentication details
- **Validation**: Must have valid type and active status to function

### Plan.md Files
- **Description**: Structured documents containing multi-step task breakdowns and execution paths
- **Fields**:
  - `title`: Brief description of the plan
  - `created`: Timestamp of creation
  - `status`: Overall status (draft, in_progress, completed, cancelled)
  - `steps`: List of individual steps to complete
  - `success_criteria`: Conditions for plan completion
  - `estimated_duration`: Estimated time to complete
- **Validation**: Must have at least one step and clear success criteria

### Plan Steps
- **Description**: Individual actions within a Plan.md file
- **Fields**:
  - `step_number`: Sequential number of the step
  - `description`: What needs to be done
  - `type`: Action type (email, social_post, file_operation, etc.)
  - `status`: Step status (pending, in_progress, completed, failed)
  - `assigned_to`: Who is responsible (AI, human, MCP_server)
  - `dependencies`: Other steps that must be completed first
- **Validation**: Each step must have a description and status

### MCP Server
- **Description**: Action execution engine that performs external operations on behalf of the AI
- **Fields**:
  - `name`: Name of the server (email, social_media, api_connector)
  - `status`: Current status (active, paused, error)
  - `capabilities`: List of actions the server can perform
  - `credentials`: Secure reference to external service credentials
  - `last_action`: Timestamp of last executed action
- **Validation**: Must have valid capabilities and active status

### Approval Queue Items
- **Description**: Pending actions requiring human intervention before execution
- **Fields**:
  - `request_type`: Type of approval needed (financial, relationship, irreversible)
  - `created`: Timestamp of approval request creation
  - `expires`: Timestamp when request expires if not acted upon
  - `urgency`: Priority level (low, medium, high, critical)
  - `details`: Specific information about what needs approval
  - `requested_by`: What initiated the approval request
  - `status`: Current status (pending, approved, rejected, expired)
- **Validation**: Must have valid type, status, and expiration date

### Audit Logs
- **Description**: Comprehensive records of all automated and approved actions
- **Fields**:
  - `timestamp`: When the action occurred
  - `action_type`: Type of action taken (processed_email, sent_message, created_plan, etc.)
  - `initiator`: What caused the action (watcher, Claude, MCP_server, human)
  - `result`: Outcome of the action (success, partial_success, failure)
  - `details`: Additional information about the action
  - `approved_by`: If human approval was required, who approved it
- **Validation**: Must have timestamp, action type, and result

## State Transitions

### Plan.md Lifecycle
1. **Draft**: Created by Claude Code when processing complex action file
2. **In Progress**: Individual steps begin execution
3. **Completed**: All steps completed successfully
4. **Cancelled**: Plan abandoned due to error or changed requirements

### Plan Step Lifecycle
1. **Pending**: Step created as part of Plan.md
2. **In Progress**: Step execution begun
3. **Completed**: Step completed successfully
4. **Failed**: Step execution failed, may require retry or alternative

### Approval Request Lifecycle
1. **Pending**: Created when sensitive action detected
2. **Approved**: Human confirmed the action
3. **Rejected**: Human denied the action
4. **Expired**: Human did not respond within timeframe

## File Formats

### Plan.md Template
```yaml
---
title: Process quarterly financial report
created: 2026-01-25T10:30:00Z
status: draft
estimated_duration: 2 days
success_criteria: Financial report completed and shared with stakeholders
---
# Plan: Process quarterly financial report

## Overview
Process the quarterly financial report and distribute to stakeholders.

## Steps
1. [ ] Gather financial data from accounting system
2. [ ] Compile report in Excel format
3. [ ] Review report with finance team
4. [ ] Distribute to stakeholders via email
5. [ ] Archive report in financial records
```

### Approval Request Template
```yaml
---
request_type: financial
created: 2026-01-25T10:45:00Z
expires: 2026-01-26T10:45:00Z
urgency: high
status: pending
---
# Approval Request: Payment to Vendor

## Details
- Vendor: ABC Supplies Inc.
- Amount: $2,500.00
- Invoice: INV-2026-01-1245
- Due Date: 2026-01-30

## Action Required
Please approve or reject this payment request.
- [ ] Approve
- [ ] Reject
- [ ] Need more information

## Notes
Payment for office supplies for Q1 2026.
```