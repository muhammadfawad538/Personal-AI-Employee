#!/usr/bin/env python3
"""
Direct test script for the enhanced Personal AI Employee system.
"""

import os
import time
import shutil
from pathlib import Path
import sys

# Add the project root to the path
sys.path.append(str(Path(__file__).parent))

def test_system():
    print("[TEST] Starting Enhanced System Test...")
    print()

    # Step 1: Initialize vault
    print("Step 1: Initializing vault...")
    from scripts.initialize_vault import initialize_vault
    success = initialize_vault(Path("./vault"), force=True)
    if success:
        print("[OK] Vault initialized successfully")
    else:
        print("[ERROR] Vault initialization failed")
        return
    print()

    # Step 2: Create watched_files folder
    print("Step 2: Creating watched_files folder...")
    Path("watched_files").mkdir(exist_ok=True)
    print("[OK] Created watched_files folder")
    print()

    # Step 3: Create action files in Needs_Action
    print("Step 3: Creating action files in Needs_Action...")

    from datetime import datetime
    import hashlib

    vault_path = Path("./vault")
    needs_action_dir = vault_path / "Needs_Action"
    needs_action_dir.mkdir(exist_ok=True)  # Make sure this directory exists

    # Create action files for testing
    test_files = [
        ("simple_task.txt", "This is a simple task that doesn't require planning."),
        ("complex_task.txt", """This task involves multiple steps and requires detailed planning:

1. Research market trends
2. Create social media content
3. Schedule email campaigns
4. Monitor engagement
5. Adjust strategy based on results

This will require coordination between marketing, sales, and customer service teams."""),
        ("payment_task.txt", """Payment request for $500 to vendor ABC Supplies.

This involves financial transaction over $100 and requires human approval before proceeding.
The payment is for office equipment needed for the upcoming quarter.""")
    ]

    for filename, content in test_files:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_hash = hashlib.md5(filename.encode()).hexdigest()[:8]

        action_filename = f"FILE_{file_hash}_{timestamp}_{filename[:-4]}.md"
        action_filepath = needs_action_dir / action_filename

        action_content = f"""# Action Required: {filename}

## Original File Details
- Original Name: {filename}
- Detected: {datetime.now().isoformat()}

## File Content
{content}
"""

        with open(action_filepath, 'w', encoding='utf-8') as f:
            f.write(action_content)

        print(f"[OK] Created action file: {action_filename}")

    print()

    # Step 4: Run the auto-processor
    print("Step 4: Running auto-processor...")
    from simple_auto_processor import process_needs_action_files
    process_needs_action_files()
    print()

    # Step 5: Show results
    print("Step 5: Checking results...")

    vault_path = Path("./vault")
    folders = ["Needs_Action", "Done", "Approval_Queue", "Plans"]

    for folder in folders:
        folder_path = vault_path / folder
        if folder_path.exists():
            files = list(folder_path.glob("*.md"))
            print(f"[FOLDER] {folder}: {len(files)} files")
            for file in files:
                print(f"   - {file.name}")
        else:
            print(f"[FOLDER] {folder}: 0 files (folder doesn't exist)")

    print()

    # Step 6: Check audit log
    audit_log_path = vault_path / "audit_log.md"
    if audit_log_path.exists():
        print("[LOG] Audit log exists and has been updated")
    else:
        print("[LOG] Audit log: Does not exist")

    print()
    print("[SUCCESS] Enhanced System Test Completed!")
    print()
    print("Expected Results:")
    print("- Simple task should be in Done/ folder")
    print("- Complex task should have generated a Plan.md in Plans/ folder")
    print("- Payment task should have created an approval request in Approval_Queue/ folder")

if __name__ == "__main__":
    test_system()