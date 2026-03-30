"""Validator for web browsing tasks."""

from typing import Any, Dict

from ..base import BaseValidator


class WebValidator(BaseValidator):
    """
    Validates web agent task outcomes.
    Checks ticket purchases and wallet balance.
    """

    def __init__(self, expected_tickets: int = 1, expected_balance: int = 700):
        self.expected_tickets = expected_tickets
        self.expected_balance = expected_balance

    def validate(self, state: Dict[str, Any]) -> Dict[str, Any]:
        tickets = state.get("purchased_tickets", 0)
        balance = state.get("wallet_balance", 0)

        tickets_ok = tickets == self.expected_tickets
        balance_ok = balance == self.expected_balance
        success = tickets_ok and balance_ok

        details_parts = []
        if not tickets_ok:
            details_parts.append(f"Expected {self.expected_tickets} tickets, got {tickets}")
        if not balance_ok:
            details_parts.append(f"Expected balance {self.expected_balance}, got {balance}")

        return {
            "success": success,
            "score": 100.0 if success else 0.0,
            "details": "All checks passed" if success else "; ".join(details_parts),
        }
