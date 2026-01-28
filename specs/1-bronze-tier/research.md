# Research: Bronze Tier - Personal AI Employee Foundation

**Feature**: Bronze Tier Implementation
**Date**: 2026-01-24

## Decision Points & Findings

### 1. Watcher Implementation Choice

**Decision**: Implement File System Watcher for Bronze Tier
**Rationale**: File system monitoring is simpler to implement and test than Gmail API integration, requiring fewer dependencies and authentication complexities. This allows for faster initial implementation and validation of the core architecture.
**Alternatives considered**:
- Gmail Watcher: Requires OAuth setup, Google API credentials, network connectivity
- WhatsApp Watcher: Requires Playwright, browser automation, potential ToS issues
- File System Watcher: Simple file monitoring, no external dependencies, easy to test

### 2. Vault Initialization Approach

**Decision**: Create Python script for vault structure setup
**Rationale**: A dedicated initialization script ensures consistent vault structure across installations and provides a clear entry point for users.
**Alternatives considered**:
- Manual creation: Prone to errors, inconsistent setup
- Claude Code initialization: Too complex for initial setup
- Python script: Automated, consistent, customizable

### 3. File Format Standards

**Decision**: Use Markdown with YAML frontmatter for action files
**Rationale**: YAML frontmatter provides structured metadata while maintaining human-readability, fitting well with Obsidian's capabilities.
**Alternatives considered**:
- Pure Markdown: Lacks structured metadata
- JSON files: Machine-readable but less human-friendly
- Markdown with YAML frontmatter: Best of both worlds

### 4. Watcher Architecture Pattern

**Decision**: Implement base watcher class with inheritance
**Rationale**: Following the template from the original document, this provides a consistent interface for all watcher types while allowing specific implementations.
**Alternatives considered**:
- Separate standalone scripts: Less maintainable, more code duplication
- Base class inheritance: Consistent interface, easier to extend

## Technology Choices

### Python Version
Using Python 3.13+ as specified in the original project requirements for the Bronze tier.

### File Monitoring
Using the `watchdog` library for file system monitoring, which is the standard approach for cross-platform file system events in Python.

### Obsidian Integration
Leveraging Obsidian's native Markdown support and file system access for the vault implementation.

## Implementation Notes

1. The file system watcher will monitor a designated drop folder for new files
2. When files are detected, the watcher will create corresponding .md files in the /Needs_Action folder
3. Claude Code will periodically process files in the /Needs_Action folder
4. Processed files will be moved to the /Done folder
5. Dashboard.md will be updated with relevant metrics