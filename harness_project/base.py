"""Abstract base classes and data structures for the Agent Evaluation Harness."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
from datetime import datetime


@dataclass
class TraceEntry:
    """A single step in the evaluation trace."""
    step: int
    observation: str
    action: Dict[str, Any]
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class EvaluationResult:
    """Result of an agent evaluation run."""
    success: bool
    score: float
    trace: List[TraceEntry]
    metadata: Dict[str, Any] = field(default_factory=dict)


class BaseAgent(ABC):
    """Abstract base class for all agents."""

    @abstractmethod
    def act(self, observation: str, task: str) -> Dict[str, Any]:
        """
        Decide the next action based on an observation and task instruction.

        Returns:
            Dict with keys: 'thought', 'tool', 'params'
        """
        ...

    @abstractmethod
    def reset(self) -> None:
        """Reset agent state for a new evaluation run."""
        ...


class BaseEnvironment(ABC):
    """Abstract base class for all environments."""

    @abstractmethod
    def execute(self, tool_name: str, params: Dict[str, Any]) -> str:
        """Execute a tool action and return the observation string."""
        ...

    @abstractmethod
    def get_state(self) -> Dict[str, Any]:
        """Return the current environment state."""
        ...

    @abstractmethod
    def reset(self) -> None:
        """Reset environment to initial state."""
        ...


class BaseValidator(ABC):
    """Abstract base class for evaluation validators."""

    @abstractmethod
    def validate(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate the final environment state.

        Returns:
            Dict with keys: 'success' (bool), 'score' (float), 'details' (str)
        """
        ...
