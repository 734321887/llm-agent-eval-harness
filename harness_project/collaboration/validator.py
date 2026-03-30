"""Collaboration Validator - 协作成果验证器

验证多 Agent 协作的产出质量，从多个维度打分：
- 架构完整性
- 代码质量
- 文档覆盖
- 测试覆盖
"""

from typing import Any, Dict, List
from ..base import BaseValidator


class CollaborationValidator(BaseValidator):
    """多智能体协作成果验证器

    验证规则:
    1. 必须有架构文档 (architecture/plan)
    2. 必须有源代码
    3. 必须有至少一份文档
    4. 必须有测试代码
    5. 加分项：测试报告、跨 Agent 消息通信
    """

    def __init__(self,
                 required_artifacts: List[str] = None,
                 required_types: List[str] = None,
                 min_artifact_count: int = 5):
        self.required_artifacts = required_artifacts or [
            "project_plan.md",
            "architecture.md",
            "harness_core.py",
            "api_reference.md",
            "test_unit.py",
        ]
        self.required_types = required_types or [
            "plan", "architecture", "source_code",
            "documentation", "test_code",
        ]
        self.min_artifact_count = min_artifact_count

    def validate(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """验证协作成果"""
        scores = {}
        details = []

        artifact_names = set(state.get("artifact_names", []))
        artifact_types = state.get("artifact_types", {})
        types_present = set(artifact_types.values())

        # 1. 必需制品检查
        found_required = sum(
            1 for a in self.required_artifacts if a in artifact_names
        )
        req_score = found_required / len(self.required_artifacts) if self.required_artifacts else 1.0
        scores["required_artifacts"] = req_score
        details.append(
            f"Required artifacts: {found_required}/{len(self.required_artifacts)} "
            f"({', '.join(a for a in self.required_artifacts if a in artifact_names)})"
        )

        # 2. 类型覆盖检查
        found_types = sum(1 for t in self.required_types if t in types_present)
        type_score = found_types / len(self.required_types) if self.required_types else 1.0
        scores["type_coverage"] = type_score
        details.append(
            f"Type coverage: {found_types}/{len(self.required_types)} "
            f"(present: {', '.join(types_present)})"
        )

        # 3. 数量检查
        count = state.get("artifact_count", 0)
        count_score = min(count / self.min_artifact_count, 1.0)
        scores["artifact_count"] = count_score
        details.append(f"Artifact count: {count} (min: {self.min_artifact_count})")

        # 4. 协作检查 (消息通信)
        msg_count = state.get("message_count", 0)
        collab_score = min(msg_count / 3, 1.0)  # 至少3条消息为满分
        scores["collaboration"] = collab_score
        details.append(f"Inter-agent messages: {msg_count}")

        # 5. 多作者检查
        authors = set(state.get("artifact_authors", {}).values())
        author_score = min(len(authors) / 3, 1.0)  # 至少3个不同作者
        scores["multi_author"] = author_score
        details.append(f"Distinct authors: {len(authors)} ({', '.join(authors)})")

        # 综合评分
        weights = {
            "required_artifacts": 0.30,
            "type_coverage": 0.25,
            "artifact_count": 0.15,
            "collaboration": 0.15,
            "multi_author": 0.15,
        }

        final_score = sum(scores[k] * weights[k] for k in weights)
        final_score_100 = round(final_score * 100, 1)
        success = final_score >= 0.7

        return {
            "success": success,
            "score": final_score_100,
            "details": "\n".join(details),
            "dimension_scores": {k: round(v * 100, 1) for k, v in scores.items()},
            "weights": weights,
        }
