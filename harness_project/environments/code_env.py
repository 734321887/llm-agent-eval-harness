"""Simulated file system environment for code agent evaluation."""

import logging
from typing import Any, Dict

from ..base import BaseEnvironment


class CodeEnvironment(BaseEnvironment):
    """
    A simulated file system environment for code writing and testing.
    Supports write_file, read_file, and run_test operations.
    """

    def __init__(self):
        self.files: Dict[str, str] = {}
        self.logs: list = []

    def execute(self, tool_name: str, params: Dict[str, Any]) -> str:
        self.logs.append({"tool": tool_name, "params": params})

        if tool_name == "write_file":
            filename = params.get("filename", "")
            content = params.get("content", "")
            self.files[filename] = content
            return f"Success: {filename} saved."

        elif tool_name == "read_file":
            filename = params.get("filename", "")
            return self.files.get(filename, "Error: File not found.")

        elif tool_name == "run_test":
            filename = params.get("filename", "")
            file_content = self.files.get(filename, "")
            if file_content and "hello" in file_content:
                return "Test Passed: Output is Hello World"
            return "Test Failed: Incorrect output"

        else:
            return f"Unknown Tool: {tool_name}"

    def get_state(self) -> Dict[str, Any]:
        return {
            "files": dict(self.files),
            "total_operations": len(self.logs),
        }

    def reset(self) -> None:
        self.files.clear()
        self.logs.clear()
