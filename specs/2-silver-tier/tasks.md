---
description: "Task list for Silver Tier - Enhanced AI Employee Capabilities implementation"
---

# Tasks: Silver Tier - Enhanced AI Employee Capabilities

**Input**: Design documents from `/specs/2-silver-tier/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, quickstart.md

**Tests**: No explicit tests requested in the specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Project Structure** follows the plan.md: `watchers/`, `mcp_servers/`, `processors/`, `vault/`, `scripts/`
- All paths are relative to repository root

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Install additional dependencies for Silver tier: google-api-python-client, requests, aiohttp
- [x] T002 Create mcp_servers directory structure
- [x] T003 Create processors directory structure

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T004 Extend base watcher class to support new channel types in watchers/base_watcher.py
- [x] T005 Create base MCP server class in mcp_servers/base_mcp_server.py
- [x] T006 Create audit trail processor in processors/audit_trail.py
- [x] T007 Add Approval_Queue folder to vault structure
- [x] T008 Update Company_Handbook.md with Silver tier rules

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Multi-Channel Watcher Integration (Priority: P1) 🎯 MVP

**Goal**: Implement Gmail and WhatsApp watchers alongside existing file system watcher to create multi-channel perception capabilities

**Independent Test**: User can configure and run all three watcher types simultaneously, with each creating action files in /Needs_Action when triggered.

### Implementation for User Story 1

- [x] T009 [P] [US1] Create Gmail watcher implementation in watchers/gmail_watcher.py
- [x] T010 [P] [US1] Create WhatsApp watcher implementation in watchers/whatsapp_watcher.py
- [x] T011 [US1] Implement OAuth 2.0 authentication for Gmail watcher
- [x] T012 [US1] Implement WhatsApp Business API integration
- [x] T013 [US1] Add multi-channel configuration to run_watchers.py
- [x] T014 [US1] Test simultaneous operation of multiple watcher types
- [x] T015 [US1] Validate 95% reliability in multi-channel operation

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Claude Code Reasoning Loops with Plan.md Generation (Priority: P1)

**Goal**: Enable Claude Code to generate Plan.md files that break down complex tasks into structured steps

**Independent Test**: Claude Code receives complex action files and generates Plan.md files with logical steps and clear success criteria.

### Implementation for User Story 2

- [x] T016 [P] [US2] Create plan generator processor in processors/plan_generator.py
- [x] T017 [US2] Implement Plan.md file creation with YAML frontmatter
- [x] T018 [US2] Add structured step generation for complex tasks
- [x] T019 [US2] Implement plan status tracking and updates
- [x] T020 [US2] Create Plan.md template based on data model
- [x] T021 [US2] Test Plan.md generation with complex action files
- [x] T022 [US2] Validate 90% success rate within 2-minute timeframe

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - One Working MCP Server for External Actions (Priority: P1)

**Goal**: Implement at least one MCP server capable of executing external actions like sending emails

**Independent Test**: System can execute planned actions through MCP server based on completed Plan.md files.

### Implementation for User Story 3

- [x] T023 [P] [US3] Create email MCP server implementation in mcp_servers/email_mcp_server.py
- [x] T024 [P] [US3] Create social media MCP server implementation in mcp_servers/social_media_mcp_server.py
- [x] T025 [US3] Implement MCP server orchestration in scripts/run_mcp_servers.py
- [x] T026 [US3] Add email sending functionality with proper authentication
- [x] T027 [US3] Add social media posting capabilities
- [x] T028 [US3] Test external action execution success rate
- [x] T029 [US3] Validate 98% success rate for external actions

**Checkpoint**: At this point, User Stories 1, 2, AND 3 should all work independently

---

## Phase 6: User Story 4 - Human-in-the-Loop Approval Workflows (Priority: P2)

**Goal**: Implement approval workflows that require human intervention for sensitive operations

**Independent Test**: When action files contain sensitive operations, system creates approval requests in Approval_Queue requiring human action.

### Implementation for User Story 4

- [x] T030 [P] [US4] Create approval processor in processors/approval_processor.py
- [x] T031 [US4] Implement approval request file creation in Approval_Queue folder
- [x] T032 [US4] Add approval workflow logic with pause/resume functionality
- [x] T033 [US4] Create approval request templates based on data model
- [x] T034 [US4] Implement approval/rejection handling
- [x] T035 [US4] Add approval timeout and expiration logic
- [x] T036 [US4] Test 100% identification of sensitive operations

**Checkpoint**: All user stories should now be independently functional

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T037 [P] Update quickstart.md with Silver tier setup instructions
- [x] T038 Create process_approvals.py script for handling approval workflow
- [x] T039 [P] Add configuration options for Silver tier features
- [x] T040 Integrate all components for end-to-end testing
- [x] T041 Update audit trail to capture all Silver tier actions
- [x] T042 Run complete Silver tier validation tests
- [x] T043 Update documentation for all new features

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational (Phase 2) - May integrate with US1 but should be independently testable
- **User Story 3 (P1)**: Can start after Foundational (Phase 2) - May integrate with US1/US2 but should be independently testable
- **User Story 4 (P2)**: Can start after Foundational (Phase 2) - Integrates with US1/US2/US3 but should be independently testable

### Within Each User Story

- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All models within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch all parallel tasks for User Story 1 together:
Task: "Create Gmail watcher implementation in watchers/gmail_watcher.py"
Task: "Create WhatsApp watcher implementation in watchers/whatsapp_watcher.py"
Task: "Implement OAuth 2.0 authentication for Gmail watcher"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Add User Story 4 → Test independently → Deploy/Demo
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
   - Developer D: User Story 4
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [US1], [US2], [US3], [US4] labels map tasks to specific user stories for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence