"""Code writing agent that simulates an LLM writing code files."""

import logging
from typing import Any, Dict

from ..base import BaseAgent


class CodeAgent(BaseAgent):
    """
    Simulates an LLM-based Agent that writes code.
    Follows a sequence: write file -> finish.
    """

    def __init__(self, filename: str = "app.py", content: str = "print('hello world')"):
        self.filename = filename
        self.content = content
        self.step = 0

    def act(self, observation: str, task: str) -> Dict[str, Any]:
        self.step += 1

        if self.step == 1:
            return {
                "thought": f"I will write the {self.filename} script.",
                "tool": "write_file",
                "params": {"filename": self.filename, "content": self.content},
            }
        return {
            "thought": "My job is done.",
            "tool": "finish_task",
            "params": {},
        }

    def reset(self) -> None:
        self.step = 0
