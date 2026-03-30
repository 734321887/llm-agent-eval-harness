"""Web browsing agent that simulates LLM-based web interaction."""

import logging
from typing import Any, Dict

from ..base import BaseAgent


class MockWebAgent(BaseAgent):
    """
    Simulates an LLM-based Agent interacting with a browser environment.
    Follows a hardcoded 3-step sequence: navigate -> click -> finish.
    """

    def __init__(self):
        self.step = 0

    def act(self, observation: str, task: str) -> Dict[str, Any]:
        self.step += 1

        if self.step == 1:
            return {
                "thought": "I need to go to the ticket booking website.",
                "tool": "navigate",
                "params": {"url": "https://flight-booking.sim/ticket"},
            }
        elif self.step == 2:
            return {
                "thought": "I am on the page. I should click the 'Buy Ticket' button.",
                "tool": "click",
                "params": {"selector": "#buy-ticket-btn"},
            }
        elif self.step == 3:
            return {
                "thought": "The ticket is bought. I am done.",
                "tool": "finish_task",
                "params": {},
            }
        else:
            return {"thought": "I don't know what to do.", "tool": "finish_task", "params": {}}

    def reset(self) -> None:
        self.step = 0
