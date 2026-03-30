"""Simulated browser environment for web agent evaluation."""

import logging
from typing import Any, Dict

from ..base import BaseEnvironment


class MockWebEnvironment(BaseEnvironment):
    """
    A simulated Browser Environment (similar to WebArena).
    Tracks internal state like URL, loaded elements, and ticket purchases.
    """

    def __init__(self):
        self._initial_state = {
            "current_url": "about:blank",
            "purchased_tickets": 0,
            "wallet_balance": 1000,
        }
        self.state = dict(self._initial_state)
        self.pages = {
            "https://flight-booking.sim/ticket": {
                "elements": ["#buy-ticket-btn"]
            }
        }

    def execute(self, tool_name: str, params: Dict[str, Any]) -> str:
        if tool_name == "navigate":
            url = params.get("url")
            if url in self.pages:
                self.state["current_url"] = url
                return f"Successfully navigated to {url}. Loaded elements: {self.pages[url]['elements']}"
            return f"404 Not Found: {url}"

        elif tool_name == "click":
            selector = params.get("selector")
            current_page = self.pages.get(self.state["current_url"])
            if current_page and selector in current_page["elements"]:
                if selector == "#buy-ticket-btn":
                    self.state["purchased_tickets"] += 1
                    self.state["wallet_balance"] -= 300
                    return "Success: Ticket purchased. Wallet charged $300."
            return f"Error: Element {selector} not found on current page."

        else:
            return f"Unknown action: {tool_name}"

    def get_state(self) -> Dict[str, Any]:
        return dict(self.state)

    def reset(self) -> None:
        self.state = dict(self._initial_state)
