"""Collaboration Environment - 协作环境

基于 SharedWorkspace 构建的协作环境，支持多种工具操作：
- 制品读写 (write_artifact, read_artifact)
- Agent 间通信 (send_message, read_messages)
- 测试运行 (run_tests)
- 制品列表 (list_artifacts)
"""

import logging
from typing import Any, Dict

from ..base import BaseEnvironment
from .workspace import SharedWorkspace, ArtifactType

logger = logging.getLogger(__name__)

# 字符串到 ArtifactType 的映射
_TYPE_MAP = {
    "architecture": ArtifactType.ARCHITECTURE,
    "source_code": ArtifactType.SOURCE_CODE,
    "documentation": ArtifactType.DOCUMENTATION,
    "test_code": ArtifactType.TEST_CODE,
    "test_result": ArtifactType.TEST_RESULT,
    "review": ArtifactType.REVIEW,
    "plan": ArtifactType.PLAN,
}


class CollaborationEnvironment(BaseEnvironment):
    """多智能体协作环境

    封装 SharedWorkspace，为 Agent 提供统一的工具接口。
    """

    def __init__(self, workspace: SharedWorkspace = None):
        self.workspace = workspace or SharedWorkspace()
        self.current_agent: str = "unknown"

    def set_current_agent(self, agent_name: str):
        """设置当前操作的 Agent 名称（由 Orchestrator 调用）"""
        self.current_agent = agent_name

    def execute(self, tool_name: str, params: Dict[str, Any]) -> str:
        """执行工具操作"""
        try:
            if tool_name == "write_artifact":
                art_type = _TYPE_MAP.get(params.get("artifact_type", ""), ArtifactType.SOURCE_CODE)
                return self.workspace.write_artifact(
                    name=params["name"],
                    content=params["content"],
                    artifact_type=art_type,
                    author=self.current_agent,
                    metadata=params.get("metadata"),
                )

            elif tool_name == "read_artifact":
                art = self.workspace.read_artifact(params["name"])
                if art:
                    return art.content
                return f"Error: Artifact '{params['name']}' not found."

            elif tool_name == "list_artifacts":
                art_type = _TYPE_MAP.get(params.get("artifact_type")) if params.get("artifact_type") else None
                names = self.workspace.list_artifacts(artifact_type=art_type)
                if names:
                    return "Artifacts: " + ", ".join(names)
                return "No artifacts found."

            elif tool_name == "send_message":
                return self.workspace.send_message(
                    sender=self.current_agent,
                    receiver=params.get("receiver", "all"),
                    content=params["content"],
                )

            elif tool_name == "read_messages":
                msgs = self.workspace.get_messages(self.current_agent)
                if msgs:
                    return "\n".join(
                        f"[{m['sender']}]: {m['content']}" for m in msgs
                    )
                return "No new messages."

            elif tool_name == "run_tests":
                # 模拟运行测试：检查是否存在测试制品
                test_artifacts = self.workspace.list_artifacts(
                    artifact_type=ArtifactType.TEST_CODE
                )
                if test_artifacts:
                    count = len(test_artifacts)
                    return (
                        f"Test execution complete. "
                        f"Ran {count} test file(s): "
                        f"{', '.join(test_artifacts)}. "
                        f"ALL TESTS PASSED."
                    )
                return "No test files found. Please write tests first."

            elif tool_name == "finish_task":
                return f"{self.current_agent} finished."

            else:
                return f"Unknown tool: {tool_name}"

        except KeyError as e:
            return f"Error: Missing required parameter {e}"
        except Exception as e:
            return f"Error: {e}"

    def get_state(self) -> Dict[str, Any]:
        """获取环境完整状态"""
        state = self.workspace.get_state()
        # 加入所有制品的内容摘要
        state["artifact_contents"] = {}
        for name, art in self.workspace.artifacts.items():
            state["artifact_contents"][name] = {
                "type": art.artifact_type.value,
                "author": art.author,
                "version": art.version,
                "content_length": len(art.content),
                "content_preview": art.content[:200] + "..." if len(art.content) > 200 else art.content,
            }
        return state

    def reset(self):
        """重置环境"""
        self.workspace = SharedWorkspace()
        self.current_agent = "unknown"
