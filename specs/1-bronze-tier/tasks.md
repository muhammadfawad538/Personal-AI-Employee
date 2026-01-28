---
description: "Task list for Bronze Tier - Personal AI Employee Foundation implementation"
---

# Tasks: Bronze Tier - Personal AI Employee Foundation

**Input**: Design documents from `/specs/1-bronze-tier/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, quickstart.md

**Tests**: No explicit tests requested in the specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Project Structure** follows the plan.md: `watchers/`, `vault/`, `scripts/`
- All paths are relative to repository root

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create project structure directories: watchers/, vault/, scripts/
- [x] T002 [P] Install Python dependencies: watchdog for file monitoring
- [x] T003 Create requirements.txt with project dependencies

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T004 Create base watcher class in watchers/base_watcher.py
- [x] T005 [P] Create vault directory structure: vault/Inbox, vault/Needs_Action, vault/Done
- [x] T006 Create utility functions for file operations in scripts/utils.py
- [x] T007 [P] Set up logging framework for the system in scripts/logging_config.py

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Obsidian Vault Setup with Dashboard and Company Handbook (Priority: P1) 🎯 MVP

**Goal**: Create the foundational Obsidian vault structure with Dashboard.md and Company_Handbook.md

**Independent Test**: User can run initialization command and get complete vault structure with Dashboard.md showing key metrics and Company_Handbook.md containing rules of engagement.

### Implementation for User Story 1

- [x] T008 [P] Create Dashboard.md template in vault/Dashboard.md
- [x] T009 [P] Create Company_Handbook.md template in vault/Company_Handbook.md
- [x] T010 Create vault initialization script in scripts/initialize_vault.py
- [x] T011 [US1] Add command-line interface to initialization script
- [x] T012 [US1] Test vault initialization script with example data
- [x] T013 [US1] Add validation to ensure all required vault files exist

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Single Watcher Script Implementation (Priority: P1)

**Goal**: Implement a file system watcher that monitors for new files and creates action files in /Needs_Action folder

**Independent Test**: Watcher script successfully monitors a folder and creates markdown files in /Needs_Action when triggered, demonstrating the ability to wake up the AI employee.

### Implementation for User Story 2

- [x] T014 Create file system watcher implementation in watchers/filesystem_watcher.py
- [x] T015 [P] [US2] Implement file detection logic using watchdog library
- [x] T016 [US2] Create action file generation with YAML frontmatter in /Needs_Action
- [x] T017 [US2] Add error handling for file system access issues
- [x] T018 [US2] Implement watcher configuration and run loop
- [x] T019 [US2] Test file system watcher with sample files

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Claude Code Integration with Vault (Priority: P1)

**Goal**: Enable Claude Code to read from and write to the Obsidian vault

**Independent Test**: Claude Code can read files from the vault, process them, and write updated files back to the vault, demonstrating the core reasoning capability.

### Implementation for User Story 3

- [x] T020 [P] [US3] Create file reading utilities for vault access
- [x] T021 [US3] Implement file parsing for YAML frontmatter and content extraction
- [x] T022 [US3] Create file writing utilities for vault updates
- [x] T023 [US3] Implement vault scanning for files in /Needs_Action
- [x] T024 [US3] Create sample prompts for Claude Code interaction
- [x] T025 [US3] Test Claude Code integration with sample vault files

**Checkpoint**: At this point, User Stories 1, 2, AND 3 should all work independently

---

## Phase 6: User Story 4 - Basic Folder Structure Management (Priority: P2)

**Goal**: Implement proper folder organization with /Inbox, /Needs_Action, and /Done directories for workflow management

**Independent Test**: Files can be properly categorized and moved between folders as they transition from incoming to processed state.

### Implementation for User Story 4

- [x] T026 [P] [US4] Create file movement utilities between vault folders
- [x] T027 [US4] Implement file state tracking and workflow management
- [x] T028 [US4] Add dashboard update functionality when files move between folders
- [x] T029 [US4] Create workflow state validation and error handling
- [x] T030 [US4] Test complete workflow: file enters system → processed → moved to Done
- [x] T031 [US4] Add logging for file movement operations

**Checkpoint**: All user stories should now be independently functional

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T032 [P] Update documentation and README files
- [x] T033 Create run_watchers.py orchestrator script in scripts/run_watchers.py
- [x] T034 [P] Add configuration file for watcher settings
- [x] T035 Code cleanup and refactoring across all components
- [x] T036 Security validation: ensure no secrets stored in vault
- [x] T037 Run quickstart.md validation to verify complete setup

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
Task: "Create Dashboard.md template in vault/Dashboard.md"
Task: "Create Company_Handbook.md template in vault/Company_Handbook.md"
Task: "Create vault initialization script in scripts/initialize_vault.py"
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