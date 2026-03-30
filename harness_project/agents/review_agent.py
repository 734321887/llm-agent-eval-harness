"""Code review agent that simulates an LLM reviewing and testing code."""

import logging
from typing import Any, Dict

from ..base import BaseAgent


class ReviewAgent(BaseAgent):
    """
    Simulates an LLM-based Agent that reviews and tests code.
    Follows a sequence: run test -> finish.
    """

    def __init__(self, filename: str = "app.py"):
        self.filename = filename
        self.step = 0

    def act(self, observation: str, task: str) -> Dict[str, Any]:
        self.step += 1

        if self.step == 1:
            return {
                "thought": f"I will run the test on {self.filename}.",
                "tool": "run_test",
                "params": {"filename": self.filename},
            }
        return {
            "thought": "Testing complete.",
            "tool": "finish_task",
            "params": {},
        }

    def reset(self) -> None:
        self.step = 0
