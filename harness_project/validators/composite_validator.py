"""Composite validator that combines multiple validators."""

from typing import Any, Dict, List

from ..base import BaseValidator


class CompositeValidator(BaseValidator):
    """
    Combines multiple validators. All must pass for overall success.
    Score is the average of all validator scores.
    """

    def __init__(self, validators: List[BaseValidator]):
        self.validators = validators

    def validate(self, state: Dict[str, Any]) -> Dict[str, Any]:
        if not self.validators:
            return {"success": True, "score": 100.0, "details": "No validators to run."}

        results = [v.validate(state) for v in self.validators]
        all_success = all(r["success"] for r in results)
        avg_score = sum(r["score"] for r in results) / len(results)
        all_details = [r["details"] for r in results]

        return {
            "success": all_success,
            "score": avg_score,
            "details": " | ".join(all_details),
        }
