"""
Plan generator processor for the Personal AI Employee (Digital FTE) project.

This module provides functionality for Claude Code to generate Plan.md files
that break down complex tasks into structured steps with clear success criteria.
"""

import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
import uuid
import hashlib

# Add the parent directory to the path so we can import utilities
import sys
sys.path.append(str(Path(__file__).parent.parent))

from scripts.utils import write_file_with_frontmatter
from processors.audit_trail import audit_trail


class PlanGenerator:
    """
    Processor for generating structured Plan.md files from complex action files.
    """

    def __init__(self, vault_path: str = "./vault"):
        """
        Initialize the plan generator.

        Args:
            vault_path: Path to the Obsidian vault directory
        """
        self.vault_path = Path(vault_path)
        self.plans_dir = self.vault_path / "Plans"

        # Create Plans directory if it doesn't exist
        self.plans_dir.mkdir(parents=True, exist_ok=True)

        # Set up logging
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.INFO)

        # Create console handler if none exists
        if not self.logger.handlers:
            import sys
            handler = logging.StreamHandler(sys.stdout)
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)

    def generate_plan_from_action_file(self, action_file_path: Path) -> Optional[Path]:
        """
        Generate a Plan.md file from a complex action file.

        Args:
            action_file_path: Path to the action file that requires planning

        Returns:
            Path to the created Plan.md file, or None if failed
        """
        try:
            # Read the action file to understand what needs to be planned
            with open(action_file_path, 'r', encoding='utf-8') as f:
                action_content = f.read()

            # Analyze the action file to determine if it requires a plan
            if not self._requires_detailed_planning(action_content):
                self.logger.info(f"Action file {action_file_path} does not require detailed planning")
                return None

            # Extract key information from the action file
            action_info = self._analyze_action_content(action_content, action_file_path)

            # Generate a structured plan based on the action
            plan_data = self._create_structured_plan(action_info)

            # Create the Plan.md file
            plan_file_path = self._create_plan_file(plan_data, action_file_path)

            if plan_file_path:
                self.logger.info(f"Generated plan file: {plan_file_path}")

                # Log the plan generation in the audit trail
                audit_trail.log_action(
                    action_type="plan_generation",
                    initiator="claude_code",
                    result="success",
                    details=f"Plan generated from action file: {action_file_path.name}",
                    approved_by=None
                )

                return plan_file_path

        except Exception as e:
            self.logger.error(f"Error generating plan from {action_file_path}: {e}")

            # Log the failure in the audit trail
            audit_trail.log_action(
                action_type="plan_generation",
                initiator="claude_code",
                result="failure",
                details=f"Failed to generate plan from action file: {action_file_path.name}, error: {str(e)}",
                approved_by=None
            )

            return None

    def _requires_detailed_planning(self, content: str) -> bool:
        """
        Determine if an action file requires detailed planning.

        Args:
            content: Content of the action file

        Returns:
            True if detailed planning is required, False otherwise
        """
        # Look for indicators that suggest the task is complex and requires planning
        complex_indicators = [
            "multiple steps", "complex", "detailed", "involve", "requires",
            "break down", "sequence", "process", "procedure", "strategy",
            "multi-step", "elaborate", "comprehensive", "thorough", "research",
            "analyze", "coordinate", "implement", "monitor", "adjust"
        ]

        content_lower = content.lower()
        complex_count = sum(1 for indicator in complex_indicators if indicator in content_lower)

        # If we find 2 or more complex indicators, consider it complex
        return complex_count >= 2 or len(content) > 500  # Or if content is lengthy

    def _analyze_action_content(self, content: str, action_file_path: Path) -> Dict[str, Any]:
        """
        Analyze the content of an action file to extract key information.

        Args:
            content: Content of the action file
            action_file_path: Path to the action file

        Returns:
            Dictionary with analyzed information
        """
        # Extract the original file name without extension
        original_name = action_file_path.stem

        # Try to identify the main task from the content
        lines = content.split('\n')
        title_candidates = []

        # Look for title-like lines (headers or bold text)
        for line in lines:
            line = line.strip()
            if line.startswith('# ') or line.startswith('**') or line.startswith('- [ ]'):
                title_candidates.append(line.replace('#', '').replace('*', '').strip())

        # Use the first candidate as the plan title, or create a default one
        plan_title = title_candidates[0] if title_candidates else f"Plan for {original_name}"

        # Extract key details from the content
        details = {
            'title': plan_title,
            'original_action_file': str(action_file_path),
            'content_preview': content[:200] + "..." if len(content) > 200 else content,
            'estimated_complexity': self._estimate_complexity(content),
            'keywords': self._extract_keywords(content)
        }

        return details

    def _estimate_complexity(self, content: str) -> str:
        """
        Estimate the complexity of an action based on content analysis.

        Args:
            content: Content to analyze

        Returns:
            Complexity level ('simple', 'moderate', 'complex', 'very_complex')
        """
        # Count potential steps (look for numbered lists, checkboxes, etc.)
        step_indicators = ['1.', '2.', '3.', '4.', '5.', '- [ ]', '- [x]', 'step', 'first', 'then', 'next', 'finally']
        content_lower = content.lower()

        step_count = sum(content_lower.count(indicator) for indicator in step_indicators)

        if step_count >= 5:
            return 'very_complex'
        elif step_count >= 3:
            return 'complex'
        elif step_count >= 1:
            return 'moderate'
        else:
            return 'simple'

    def _extract_keywords(self, content: str) -> List[str]:
        """
        Extract keywords from content that might be relevant for planning.

        Args:
            content: Content to extract keywords from

        Returns:
            List of extracted keywords
        """
        import re

        # Extract capitalized words, email addresses, dates, and other potentially important terms
        # This is a simple approach - in a real implementation, you might use NLP techniques
        words = re.findall(r'\b[A-Z]{2,}\b|\b\w+@\w+\.\w+\b|\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b', content)

        # Remove duplicates while preserving order
        keywords = list(dict.fromkeys(words))

        return keywords[:10]  # Limit to top 10 keywords

    def _create_structured_plan(self, action_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a structured plan based on analyzed action information.

        Args:
            action_info: Dictionary with analyzed action information

        Returns:
            Dictionary with structured plan data
        """
        # Generate a unique plan ID
        plan_id = str(uuid.uuid4())[:8]

        # Create the plan structure based on complexity
        if action_info['estimated_complexity'] in ['complex', 'very_complex']:
            steps = self._generate_detailed_steps(action_info)
        else:
            steps = self._generate_basic_steps(action_info)

        plan_data = {
            'title': action_info['title'],
            'id': plan_id,
            'created': datetime.now().isoformat(),
            'status': 'draft',
            'estimated_duration': self._estimate_duration(action_info['estimated_complexity']),
            'success_criteria': self._generate_success_criteria(action_info),
            'steps': steps,
            'complexity': action_info['estimated_complexity'],
            'keywords': action_info['keywords']
        }

        return plan_data

    def _generate_detailed_steps(self, action_info: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate detailed steps for complex actions.

        Args:
            action_info: Dictionary with analyzed action information

        Returns:
            List of step dictionaries
        """
        # For complex tasks, generate more detailed steps
        steps = [
            {'step_number': 1, 'description': 'Analyze requirements and constraints', 'type': 'analysis', 'status': 'pending'},
            {'step_number': 2, 'description': 'Research necessary information', 'type': 'research', 'status': 'pending'},
            {'step_number': 3, 'description': 'Create detailed action plan', 'type': 'planning', 'status': 'pending'},
            {'step_number': 4, 'description': 'Execute primary actions', 'type': 'execution', 'status': 'pending'},
            {'step_number': 5, 'description': 'Review and validate results', 'type': 'validation', 'status': 'pending'},
            {'step_number': 6, 'description': 'Document outcomes and archive', 'type': 'documentation', 'status': 'pending'}
        ]

        # Add specific steps based on keywords
        for i, keyword in enumerate(action_info['keywords'], start=len(steps)+1):
            steps.append({
                'step_number': i,
                'description': f'Address specific requirement: {keyword}',
                'type': 'custom',
                'status': 'pending'
            })

        return steps

    def _generate_basic_steps(self, action_info: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate basic steps for simple actions.

        Args:
            action_info: Dictionary with analyzed action information

        Returns:
            List of step dictionaries
        """
        # For simple tasks, generate basic steps
        return [
            {'step_number': 1, 'description': 'Review and understand requirements', 'type': 'analysis', 'status': 'pending'},
            {'step_number': 2, 'description': 'Execute required action', 'type': 'execution', 'status': 'pending'},
            {'step_number': 3, 'description': 'Validate completion', 'type': 'validation', 'status': 'pending'}
        ]

    def _estimate_duration(self, complexity: str) -> str:
        """
        Estimate duration based on complexity.

        Args:
            complexity: Complexity level

        Returns:
            Estimated duration string
        """
        duration_map = {
            'simple': 'less than 1 hour',
            'moderate': '1-4 hours',
            'complex': '4-24 hours',
            'very_complex': '1-3 days'
        }
        return duration_map.get(complexity, 'variable')

    def _generate_success_criteria(self, action_info: Dict[str, Any]) -> str:
        """
        Generate success criteria for the plan.

        Args:
            action_info: Dictionary with analyzed action information

        Returns:
            Success criteria string
        """
        return f"Successfully complete all steps in the plan, achieve the objectives outlined in '{action_info['title']}', and document the outcomes appropriately."

    def _create_plan_file(self, plan_data: Dict[str, Any], source_file: Path) -> Optional[Path]:
        """
        Create a Plan.md file with the structured plan data.

        Args:
            plan_data: Dictionary with plan data
            source_file: Original action file that triggered the plan

        Returns:
            Path to the created plan file, or None if failed
        """
        try:
            # Generate a unique filename based on the plan title and timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_title = "".join(c for c in plan_data['title'] if c.isalnum() or c in (' ', '-', '_')).rstrip()
            plan_filename = f"Plan_{plan_data['id']}_{timestamp}_{safe_title[:50]}.md".replace(' ', '_').replace('__', '_')

            plan_file_path = self.plans_dir / plan_filename

            # Create frontmatter with plan information
            frontmatter = {
                'title': plan_data['title'],
                'id': plan_data['id'],
                'created': plan_data['created'],
                'status': plan_data['status'],
                'estimated_duration': plan_data['estimated_duration'],
                'success_criteria': plan_data['success_criteria'],
                'complexity': plan_data['complexity'],
                'source_file': str(source_file)
            }

            # Create content for the plan file
            content = self._format_plan_content(plan_data)

            # Write the plan file with frontmatter
            write_file_with_frontmatter(plan_file_path, frontmatter, content)

            return plan_file_path

        except Exception as e:
            self.logger.error(f"Error creating plan file: {e}")
            return None

    def _format_plan_content(self, plan_data: Dict[str, Any]) -> str:
        """
        Format the plan content in markdown format.

        Args:
            plan_data: Dictionary with plan data

        Returns:
            Formatted plan content as string
        """
        content = f"# Plan: {plan_data['title']}\n\n"

        content += f"## Overview\n"
        content += f"This plan outlines the approach for completing the task: {plan_data['title']}.\n\n"

        content += f"## Success Criteria\n"
        content += f"{plan_data['success_criteria']}\n\n"

        content += f"## Estimated Duration\n"
        content += f"{plan_data['estimated_duration']}\n\n"

        content += f"## Plan Steps\n"

        for step in plan_data['steps']:
            status_marker = " " if step['status'] == 'pending' else "x"
            content += f"{step['step_number']}. [ ] {step['description']}\n"

        content += f"\n## Keywords\n"
        content += f"{', '.join(plan_data['keywords']) if plan_data['keywords'] else 'None identified'}\n\n"

        content += f"## Notes\n"
        content += f"- This plan was automatically generated from an action file\n"
        content += f"- Update the checkboxes as steps are completed\n"
        content += f"- Add additional notes as needed\n\n"

        return content

    def update_plan_status(self, plan_file_path: Path, new_status: str):
        """
        Update the status of a plan file.

        Args:
            plan_file_path: Path to the plan file to update
            new_status: New status for the plan ('draft', 'in_progress', 'completed', 'cancelled')
        """
        try:
            # Read the existing plan file
            with open(plan_file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Extract frontmatter and content
            if content.startswith('---'):
                parts = content.split('---', 2)
                if len(parts) >= 3:
                    frontmatter_str = parts[1].strip()
                    body_content = parts[2].strip()

                    # Update the status in frontmatter
                    import yaml
                    frontmatter = yaml.safe_load(frontmatter_str)
                    frontmatter['status'] = new_status
                    frontmatter['last_updated'] = datetime.now().isoformat()

                    # Write the updated file
                    write_file_with_frontmatter(plan_file_path, frontmatter, body_content)

                    self.logger.info(f"Updated plan status to {new_status} for {plan_file_path.name}")

                    # Log the status update in the audit trail
                    audit_trail.log_action(
                        action_type="plan_update",
                        initiator="claude_code",
                        result="success",
                        details=f"Plan status updated to {new_status}: {plan_file_path.name}",
                        approved_by=None
                    )

        except Exception as e:
            self.logger.error(f"Error updating plan status for {plan_file_path}: {e}")


# Global instance for easy access
plan_generator = PlanGenerator()