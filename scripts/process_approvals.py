"""
Script for processing approval requests in the Personal AI Employee (Digital FTE) project.

This script provides a way to handle approval requests in the Approval_Queue folder,
allowing human reviewers to approve or reject sensitive operations.
"""

import sys
import argparse
import logging
from pathlib import Path
from typing import List

# Add the parent directory to the path so we can import the approval processor
sys.path.append(str(Path(__file__).parent.parent))

from processors.approval_processor import ApprovalProcessor


def list_pending_approvals(vault_path: str = "./vault"):
    """
    List all pending approval requests.

    Args:
        vault_path: Path to the vault directory
    """
    processor = ApprovalProcessor(vault_path)
    pending_approvals = processor.get_pending_approvals()

    if not pending_approvals:
        print("No pending approval requests found.")
        return

    print(f"Found {len(pending_approvals)} pending approval request(s):\n")
    for i, approval_file in enumerate(pending_approvals, 1):
        print(f"{i}. {approval_file.name}")

        # Read the file to show details
        try:
            with open(approval_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # Extract basic details from the content
            lines = content.split('\n')
            for line in lines:
                if line.startswith('## Details') or line.startswith('- **'):
                    print(f"   {line}")
                    if '**Reason for Approval**' in line:
                        print(f"   {lines[lines.index(line) + 1] if lines.index(line) + 1 < len(lines) else ''}")
                        break
        except Exception as e:
            print(f"   Error reading details: {e}")

        print()


def approve_request(request_file_path: str, approver: str = "human"):
    """
    Approve a specific approval request.

    Args:
        request_file_path: Path to the approval request file
        approver: Name of the person approving
    """
    processor = ApprovalProcessor()

    request_path = Path(request_file_path)
    if not request_path.exists():
        print(f"Error: Approval request file not found: {request_file_path}")
        return False

    success = processor.process_approval_response(request_path, 'approve', approver)
    if success:
        print(f"Successfully approved: {request_path.name}")
        return True
    else:
        print(f"Failed to approve: {request_path.name}")
        return False


def reject_request(request_file_path: str, approver: str = "human"):
    """
    Reject a specific approval request.

    Args:
        request_file_path: Path to the approval request file
        approver: Name of the person rejecting
    """
    processor = ApprovalProcessor()

    request_path = Path(request_file_path)
    if not request_path.exists():
        print(f"Error: Approval request file not found: {request_file_path}")
        return False

    success = processor.process_approval_response(request_path, 'reject', approver)
    if success:
        print(f"Successfully rejected: {request_path.name}")
        return True
    else:
        print(f"Failed to reject: {request_path.name}")
        return False


def interactive_approval_process(vault_path: str = "./vault"):
    """
    Interactive process to handle approval requests one by one.

    Args:
        vault_path: Path to the vault directory
    """
    processor = ApprovalProcessor(vault_path)

    pending_approvals = processor.get_pending_approvals()

    if not pending_approvals:
        print("No pending approval requests to process.")
        return

    print(f"Starting interactive approval process for {len(pending_approvals)} request(s)...\n")

    for approval_file in pending_approvals:
        print(f"Processing: {approval_file.name}\n")

        # Read and display the approval request content
        try:
            with open(approval_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # Display the content (without frontmatter for readability)
            lines = content.split('\n')
            in_frontmatter = False
            for i, line in enumerate(lines):
                if line.strip() == '---':
                    if not in_frontmatter:
                        in_frontmatter = True
                    else:
                        # Skip past frontmatter and display content
                        for j in range(i + 1, len(lines)):
                            print(lines[j])
                        break
                elif not in_frontmatter:
                    print(line)
        except Exception as e:
            print(f"Error reading file: {e}")
            continue

        # Get user input
        while True:
            response = input("\nEnter your decision ([a]pprove, [r]eject, [s]kip, [q]uit): ").lower().strip()

            if response in ['a', 'approve']:
                processor.process_approval_response(approval_file, 'approve', 'human_interactive')
                print(f"Approved: {approval_file.name}\n")
                break
            elif response in ['r', 'reject']:
                processor.process_approval_response(approval_file, 'reject', 'human_interactive')
                print(f"Rejected: {approval_file.name}\n")
                break
            elif response in ['s', 'skip']:
                print(f"Skipped: {approval_file.name}\n")
                break
            elif response in ['q', 'quit']:
                print("Quitting interactive approval process.")
                return
            else:
                print("Invalid input. Please enter 'a', 'r', 's', or 'q'.")


def check_for_expired_approvals(vault_path: str = "./vault"):
    """
    Check for and report any expired approval requests.

    Args:
        vault_path: Path to the vault directory
    """
    processor = ApprovalProcessor(vault_path)
    expired_approvals = processor.check_for_expired_approvals()

    if not expired_approvals:
        print("No expired approval requests found.")
        return

    print(f"Found {len(expired_approvals)} expired approval request(s):")
    for approval_file in expired_approvals:
        print(f"- {approval_file.name}")


def main():
    parser = argparse.ArgumentParser(description='Approval Processor for AI Employee')
    parser.add_argument(
        '--vault-path',
        type=str,
        default='./vault',
        help='Path to the Obsidian vault directory'
    )
    parser.add_argument(
        '--list',
        action='store_true',
        help='List all pending approval requests'
    )
    parser.add_argument(
        '--approve',
        type=str,
        help='Approve a specific approval request file'
    )
    parser.add_argument(
        '--reject',
        type=str,
        help='Reject a specific approval request file'
    )
    parser.add_argument(
        '--interactive',
        action='store_true',
        help='Run interactive approval process for all pending requests'
    )
    parser.add_argument(
        '--check-expired',
        action='store_true',
        help='Check for expired approval requests'
    )
    parser.add_argument(
        '--approver',
        type=str,
        default='human',
        help='Name of the approver (for approval/rejection)'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )

    args = parser.parse_args()

    # Set up logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
    )

    if args.list:
        list_pending_approvals(args.vault_path)
    elif args.approve:
        approve_request(args.approve, args.approver)
    elif args.reject:
        reject_request(args.reject, args.approver)
    elif args.interactive:
        interactive_approval_process(args.vault_path)
    elif args.check_expired:
        check_for_expired_approvals(args.vault_path)
    else:
        # If no specific action, list pending approvals
        print("No action specified. Listing pending approvals:")
        list_pending_approvals(args.vault_path)


if __name__ == "__main__":
    main()