"""Multi-Agent Collaboration Module - 多智能体协作框架

Agents with distinct roles (Architect, Doc Writer, Test Writer) collaborate
in a shared workspace to build a complete software project.
"""

from .workspace import SharedWorkspace, Artifact
from .agents import ArchitectAgent, DocAgent, TestAgent
from .environment import CollaborationEnvironment
from .orchestrator import CollaborationOrchestrator
from .validator import CollaborationValidator

__all__ = [
    "SharedWorkspace",
    "Artifact",
    "ArchitectAgent",
    "DocAgent",
    "TestAgent",
    "CollaborationEnvironment",
    "CollaborationOrchestrator",
    "CollaborationValidator",
]
