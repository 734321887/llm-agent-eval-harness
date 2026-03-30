"""Validator for code writing tasks."""

from typing import Any, Dict

from ..base import BaseValidator


class CodeValidator(BaseValidator):
    """
    Validates code agent task outcomes.
    Checks if expected files exist and contain expected content.
    """

    def __init__(self, expected_file: str = "app.py", expected_content: str = "hello"):
        self.expected_file = expected_file
        self.expected_content = expected_content

    def validate(self, state: Dict[str, Any]) -> Dict[str, Any]:
        files = state.get("files", {})

        if self.expected_file not in files:
            return {
                "success": False,
                "score": 0.0,
                "details": f"File '{self.expected_file}' not found. Files: {list(files.keys())}",
            }

        content = files[self.expected_file]
        if self.expected_content in content:
            return {
                "success": True,
                "score": 100.0,
                "details": f"File '{self.expected_file}' contains expected content.",
            }

        return {
            "success": False,
            "score": 50.0,
            "details": f"File exists but missing expected content '{self.expected_content}'.",
        }
