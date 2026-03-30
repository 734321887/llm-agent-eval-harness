"""Environment wrapper that supports multiple agents taking turns."""

import logging
from typing import Any, Dict, List

from ..base import BaseAgent, BaseEnvironment


class MultiAgentEnvironment(BaseEnvironment):
    """
    An environment wrapper that delegates execution to an inner environment
    while tracking which agent performed each action.
    """

    def __init__(self, inner_env: BaseEnvironment):
        self.inner = inner_env
        self.action_log: List[Dict[str, Any]] = []
        self.current_agent: str = ""

    def set_current_agent(self, agent_name: str) -> None:
        """Set the name of the agent currently acting."""
        self.current_agent = agent_name

    def execute(self, tool_name: str, params: Dict[str, Any]) -> str:
        result = self.inner.execute(tool_name, params)
        self.action_log.append({
            "agent": self.current_agent,
            "tool": tool_name,
            "params": params,
            "result": result,
        })
        return result

    def get_state(self) -> Dict[str, Any]:
        inner_state = self.inner.get_state()
        return {
            **inner_state,
            "action_log": list(self.action_log),
            "total_agent_actions": len(self.action_log),
        }

    def reset(self) -> None:
        self.inner.reset()
        self.action_log.clear()
        self.current_agent = ""
