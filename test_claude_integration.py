import sys
from pathlib import Path

# Add the parent directory to the path so we can import processors
sys.path.append(str(Path(__file__).parent))

from processors.plan_generator import PlanGenerator
from processors.approval_processor import ApprovalProcessor

# Initialize the processors
plan_gen = PlanGenerator()
approval_proc = ApprovalProcessor()

# Check for action files in Needs_Action and process them
vault_path = Path("vault")
needs_action_dir = vault_path / "Needs_Action"

print("Checking for action files in Needs_Action folder...")

for action_file in needs_action_dir.glob("*.md"):
    print(f"Processing action file: {action_file.name}")

    # Check if this action needs approval
    if approval_proc.check_needs_approval(action_file):
        print(f"  - Requires approval, creating approval request")
        approval_proc.create_approval_request(action_file, "Detected sensitive content")
    else:
        print(f"  - Checking if complex planning needed")
        # Try to generate a plan for complex tasks
        plan_file = plan_gen.generate_plan_from_action_file(action_file)
        if plan_file:
            print(f"  - Created plan file: {plan_file.name}")
        else:
            print(f"  - Simple task, no plan needed")

print("Processing complete!")