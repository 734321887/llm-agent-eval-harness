"""Shared Workspace - 多智能体共享工作区与制品系统

所有 Agent 在同一个 Workspace 中读写制品(Artifact)，实现信息共享与协作。
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from enum import Enum


class ArtifactType(Enum):
    """制品类型"""
    ARCHITECTURE = "architecture"      # 架构设计文档
    SOURCE_CODE = "source_code"        # 源代码
    DOCUMENTATION = "documentation"    # 用户文档
    TEST_CODE = "test_code"           # 测试代码
    TEST_RESULT = "test_result"       # 测试运行结果
    REVIEW = "review"                 # 审查意见
    PLAN = "plan"                     # 计划/任务分解


@dataclass
class Artifact:
    """一个工作制品"""
    name: str
    content: str
    artifact_type: ArtifactType
    author: str
    version: int = 1
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)


class SharedWorkspace:
    """多智能体共享工作区

    提供制品的读写、查询、版本追踪功能。
    所有 Agent 通过 workspace 进行信息交换。
    """

    def __init__(self):
        self.artifacts: Dict[str, Artifact] = {}
        self.history: List[Dict[str, Any]] = []
        self.messages: List[Dict[str, str]] = []  # 跨 Agent 消息

    def write_artifact(self, name: str, content: str,
                       artifact_type: ArtifactType, author: str,
                       metadata: Optional[Dict] = None) -> str:
        """写入或更新一个制品"""
        version = 1
        if name in self.artifacts:
            version = self.artifacts[name].version + 1

        artifact = Artifact(
            name=name,
            content=content,
            artifact_type=artifact_type,
            author=author,
            version=version,
            metadata=metadata or {},
        )
        self.artifacts[name] = artifact
        self.history.append({
            "action": "write",
            "artifact": name,
            "author": author,
            "version": version,
            "timestamp": artifact.created_at,
        })
        return f"Artifact '{name}' saved (v{version}) by {author}."

    def read_artifact(self, name: str) -> Optional[Artifact]:
        """读取一个制品"""
        return self.artifacts.get(name)

    def list_artifacts(self, artifact_type: Optional[ArtifactType] = None,
                       author: Optional[str] = None) -> List[str]:
        """列出制品名称，可按类型/作者筛选"""
        results = []
        for aname, art in self.artifacts.items():
            if artifact_type and art.artifact_type != artifact_type:
                continue
            if author and art.author != author:
                continue
            results.append(aname)
        return results

    def send_message(self, sender: str, receiver: str, content: str) -> str:
        """Agent 间发送消息"""
        msg = {"sender": sender, "receiver": receiver, "content": content,
               "timestamp": datetime.now().isoformat()}
        self.messages.append(msg)
        return f"Message sent from {sender} to {receiver}."

    def get_messages(self, receiver: str) -> List[Dict[str, str]]:
        """获取某 Agent 的未读消息"""
        return [m for m in self.messages if m["receiver"] == receiver]

    def get_state(self) -> Dict[str, Any]:
        """获取工作区完整状态快照"""
        return {
            "artifact_count": len(self.artifacts),
            "artifact_names": list(self.artifacts.keys()),
            "artifact_types": {
                name: art.artifact_type.value
                for name, art in self.artifacts.items()
            },
            "artifact_authors": {
                name: art.author
                for name, art in self.artifacts.items()
            },
            "message_count": len(self.messages),
            "history_length": len(self.history),
        }
