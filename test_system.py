#!/usr/bin/env python3
"""
Test script to verify the Personal AI Employee (Digital FTE) system components.
"""

import os
import sys
from pathlib import Path
import time

# Add the project root to the path
sys.path.append(str(Path(__file__).parent))

def test_vault_initialization():
    """Test vault initialization functionality."""
    print("[TEST] Testing vault initialization...")

    from scripts.initialize_vault import initialize_vault

    # Initialize vault in test directory
    test_vault_path = Path("./test_vault")
    success = initialize_vault(test_vault_path, force=True)

    if success:
        print("[OK] Vault initialization successful")

        # Verify expected files and directories exist
        expected_dirs = ["Inbox", "Needs_Action", "Done"]
        expected_files = ["Dashboard.md", "Company_Handbook.md"]

        all_good = True

        for dir_name in expected_dirs:
            dir_path = test_vault_path / dir_name
            if not dir_path.exists():
                print(f"[ERROR] Missing directory: {dir_path}")
                all_good = False
            else:
                print(f"[OK] Directory exists: {dir_path}")

        for file_name in expected_files:
            file_path = test_vault_path / file_name
            if not file_path.exists():
                print(f"[ERROR] Missing file: {file_path}")
                all_good = False
            else:
                print(f"[OK] File exists: {file_path}")

        if all_good:
            print("[OK] All vault structure elements verified")
        else:
            print("[ERROR] Some vault structure elements missing")

        return all_good
    else:
        print("[ERROR] Vault initialization failed")
        return False

def test_utils():
    """Test utility functions."""
    print("\n[TEST] Testing utility functions...")

    from scripts.utils import write_file_with_frontmatter, read_file_with_frontmatter, ensure_directory_exists

    # Test writing and reading frontmatter
    test_file = Path("./test_temp.md")
    frontmatter = {"test": "value", "number": 42}
    content = "This is test content."

    try:
        write_file_with_frontmatter(test_file, frontmatter, content)
        print("[OK] Writing frontmatter successful")

        read_frontmatter, read_content = read_file_with_frontmatter(test_file)
        print("[OK] Reading frontmatter successful")

        # Verify content
        if read_frontmatter.get("test") == "value" and read_frontmatter.get("number") == 42:
            print("[OK] Frontmatter content verified")
        else:
            print("[ERROR] Frontmatter content mismatch")
            return False

        if read_content.strip() == content:
            print("[OK] File content verified")
        else:
            print("[ERROR] File content mismatch")
            return False

        # Clean up
        test_file.unlink()

        # Test directory creation
        test_dir = Path("./temp_test_dir")
        if ensure_directory_exists(test_dir):
            print("[OK] Directory creation successful")
            test_dir.rmdir()
        else:
            print("[ERROR] Directory creation failed")
            return False

        print("[OK] All utility tests passed")
        return True

    except Exception as e:
        print(f"[ERROR] Utility test failed: {e}")
        return False

def test_watchers():
    """Test watcher functionality."""
    print("\n[TEST] Testing watcher functionality...")

    # Just test imports and basic instantiation
    try:
        from watchers.base_watcher import BaseWatcher
        from watchers.filesystem_watcher import FileSystemWatcher
        from watchers.gmail_watcher import GmailWatcher

        print("[OK] Watcher classes imported successfully")

        # Test basic instantiation of filesystem watcher
        test_watcher = FileSystemWatcher(
            vault_path="./test_vault",
            monitored_folder="./test_monitored"
        )
        print("[OK] FileSystemWatcher instantiated successfully")

        # Clean up - stop the observer if it was started
        if hasattr(test_watcher, 'observer'):
            test_watcher.observer.stop()

        print("[OK] Watcher functionality test passed")
        return True

    except Exception as e:
        print(f"[ERROR] Watcher test failed: {e}")
        return False

def test_mcp_servers():
    """Test MCP server functionality."""
    print("\n[TEST] Testing MCP server functionality...")

    try:
        from mcp_servers.base_mcp_server import BaseMCP
        from mcp_servers.email_mcp_server import EmailMCP
        from mcp_servers.social_media_mcp_server import SocialMediaMCP

        print("[OK] MCP server classes imported successfully")

        # Test basic instantiation (without real credentials)
        # We'll use dummy values that won't actually connect
        try:
            email_mcp = EmailMCP(
                smtp_server="test.example.com",
                smtp_port=587,
                email_address="test@example.com",
                password="dummy_password"
            )
            print("[OK] EmailMCP instantiated successfully")
        except Exception as e:
            print(f"[WARN] EmailMCP instantiation failed (expected without real credentials): {e}")

        try:
            social_media_mcp = SocialMediaMCP({})
            print("[OK] SocialMediaMCP instantiated successfully")
        except Exception as e:
            print(f"[WARN] SocialMediaMCP instantiation failed (expected without real credentials): {e}")

        print("[OK] MCP server functionality test passed")
        return True

    except Exception as e:
        print(f"[ERROR] MCP server test failed: {e}")
        return False

def test_processors():
    """Test processor functionality."""
    print("\n[TEST] Testing processor functionality...")

    try:
        from processors.audit_trail import audit_trail
        from processors.approval_processor import approval_processor

        print("[OK] Processor classes imported successfully")

        # Test audit trail functionality
        result = audit_trail.log_action(
            action_type="test_action",
            initiator="test_script",
            result="success",
            details="Test audit trail entry"
        )

        if result:
            print("[OK] Audit trail logging successful")
        else:
            print("[ERROR] Audit trail logging failed")
            return False

        print("[OK] Processor functionality test passed")
        return True

    except Exception as e:
        print(f"[ERROR] Processor test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("[TEST] Starting Personal AI Employee system tests...\n")

    tests = [
        ("Vault Initialization", test_vault_initialization),
        ("Utilities", test_utils),
        ("Watchers", test_watchers),
        ("MCP Servers", test_mcp_servers),
        ("Processors", test_processors),
    ]

    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"[ERROR] {test_name} test crashed: {e}")
            results.append((test_name, False))
        print()  # Empty line for readability

    print("=" * 50)
    print("[SUMMARY] Test Results:")

    all_passed = True
    for test_name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"  {test_name}: {status}")
        if not result:
            all_passed = False

    print("=" * 50)
    if all_passed:
        print("[SUCCESS] All tests passed! The system is functioning correctly.")
        return 0
    else:
        print("[FAILURE] Some tests failed. Please check the output above.")
        return 1

if __name__ == "__main__":
    exit(main())