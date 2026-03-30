"""Collaboration Orchestrator - 多智能体协作编排器

负责协调多个 Agent 的执行顺序、信息传递和进度追踪。
实现了 Agent 间的分阶段协作流水线。
"""

import logging
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from ..base import BaseAgent, TraceEntry
from .environment import CollaborationEnvironment

logger = logging.getLogger(__name__)


@dataclass
class AgentPhase:
    """一个 Agent 的执行阶段"""
    agent: BaseAgent
    name: str
    role: str  # 角色描述
    max_steps: int = 15


@dataclass
class CollaborationResult:
    """协作运行的完整结果"""
    success: bool
    total_score: float
    phase_results: List[Dict[str, Any]]
    trace: List[Dict[str, Any]]
    workspace_state: Dict[str, Any]
    elapsed_seconds: float
    summary: str


class CollaborationOrchestrator:
    """多智能体协作编排器

    核心功能:
    1. 按阶段调度多个 Agent（架构 -> 文档 -> 测试）
    2. 在 Agent 间传递共享工作区上下文
    3. 记录完整的执行追踪（deep-trace）
    4. 汇总各阶段评估结果
    """

    def __init__(self, environment: CollaborationEnvironment,
                 timeout: Optional[float] = None):
        self.env = environment
        self.timeout = timeout
        self.trace: List[Dict[str, Any]] = []
        self.phase_results: List[Dict[str, Any]] = []

    def run(self, phases: List[AgentPhase],
            task_description: str) -> CollaborationResult:
        """运行完整的多 Agent 协作流程"""
        start_time = time.time()
        self.trace.clear()
        self.phase_results.clear()

        self._log_header(task_description, phases)

        for phase_idx, phase in enumerate(phases):
            if self._is_timeout(start_time):
                logger.warning("Orchestrator timeout reached.")
                break

            phase_result = self._run_phase(
                phase_idx, phase, task_description, start_time
            )
            self.phase_results.append(phase_result)

        elapsed = time.time() - start_time
        return self._build_result(elapsed)

    def _run_phase(self, phase_idx: int, phase: AgentPhase,
                   task: str, start_time: float) -> Dict[str, Any]:
        """执行单个 Agent 阶段"""
        agent_name = phase.name
        self.env.set_current_agent(agent_name)

        logger.info(f"\n{'='*60}")
        logger.info(f"  Phase {phase_idx + 1}: {agent_name} ({phase.role})")
        logger.info(f"{'='*60}")

        observation = f"You are {agent_name} ({phase.role}). Task: {task}"
        steps_taken = 0
        actions_log = []

        for step in range(phase.max_steps):
            if self._is_timeout(start_time):
                break

            action = phase.agent.act(observation, task)
            tool = action.get("tool", "")
            params = action.get("params", {})
            thought = action.get("thought", "")

            # 记录追踪
            trace_entry = {
                "phase": phase_idx + 1,
                "agent": agent_name,
                "step": step + 1,
                "thought": thought,
                "tool": tool,
                "params": _safe_params(params),
            }

            logger.info(f"\n  [{agent_name} Step {step + 1}]")
            logger.info(f"  Thought: {thought}")
            logger.info(f"  Action: {tool}({_brief_params(params)})")

            if tool == "finish_task":
                trace_entry["result"] = "Task finished"
                self.trace.append(trace_entry)
                actions_log.append(trace_entry)
                logger.info(f"  -> {agent_name} declared task finished.")
                steps_taken = step + 1
                break

            # 执行工具
            result = self.env.execute(tool, params)
            trace_entry["result"] = result[:300]  # 截断长结果
            self.trace.append(trace_entry)
            actions_log.append(trace_entry)

            logger.info(f"  Result: {result[:150]}{'...' if len(result) > 150 else ''}")
            observation = result
            steps_taken = step + 1

        # 统计该阶段的产出
        artifacts_created = [
            t["params"].get("name", "?")
            for t in actions_log
            if t["tool"] == "write_artifact"
        ]

        return {
            "agent": agent_name,
            "role": phase.role,
            "steps": steps_taken,
            "artifacts_created": artifacts_created,
            "actions": len(actions_log),
        }

    def _build_result(self, elapsed: float) -> CollaborationResult:
        """构建最终结果"""
        state = self.env.get_state()

        # 计算总分（基于产出的完整性）
        total_artifacts = state.get("artifact_count", 0)
        types_present = set(state.get("artifact_types", {}).values())

        # 评分维度
        scores = {}

        # 1. 架构完整性 (是否有计划 + 架构)
        has_plan = "plan" in types_present
        has_arch = "architecture" in types_present
        scores["architecture"] = (1.0 if has_plan else 0.0) + (1.0 if has_arch else 0.0)

        # 2. 代码产出 (是否有源代码)
        has_code = "source_code" in types_present
        scores["code"] = 2.0 if has_code else 0.0

        # 3. 文档完整性
        doc_count = sum(1 for t in types_present if t == "documentation")
        doc_artifacts = [n for n, t in state.get("artifact_types", {}).items() if t == "documentation"]
        scores["documentation"] = min(len(doc_artifacts), 2)

        # 4. 测试覆盖
        has_tests = "test_code" in types_present
        has_report = "test_result" in types_present
        scores["testing"] = (1.0 if has_tests else 0.0) + (1.0 if has_report else 0.0)

        max_score = 10.0
        raw_score = sum(scores.values())
        total_score = round((raw_score / max_score) * 100, 1)
        success = total_score >= 60

        # 生成摘要
        summary_lines = [
            f"Multi-Agent Collaboration Complete",
            f"Total Score: {total_score}/100 ({'PASS' if success else 'FAIL'})",
            f"Artifacts Produced: {total_artifacts}",
            f"",
            f"Score Breakdown:",
        ]
        for dim, s in scores.items():
            summary_lines.append(f"  {dim}: {s:.1f}/{2.0}")

        summary_lines.extend([
            f"",
            f"Phase Summary:",
        ])
        for pr in self.phase_results:
            summary_lines.append(
                f"  {pr['agent']} ({pr['role']}): "
                f"{pr['steps']} steps, "
                f"{len(pr['artifacts_created'])} artifacts"
            )

        summary = "\n".join(summary_lines)

        return CollaborationResult(
            success=success,
            total_score=total_score,
            phase_results=self.phase_results,
            trace=self.trace,
            workspace_state=state,
            elapsed_seconds=round(elapsed, 3),
            summary=summary,
        )

    def _is_timeout(self, start_time: float) -> bool:
        if self.timeout is None:
            return False
        return (time.time() - start_time) > self.timeout

    def _log_header(self, task: str, phases: List[AgentPhase]):
        logger.info(f"\n{'#'*60}")
        logger.info(f"  MULTI-AGENT COLLABORATION HARNESS")
        logger.info(f"{'#'*60}")
        logger.info(f"  Task: {task}")
        logger.info(f"  Agents: {len(phases)}")
        for i, p in enumerate(phases):
            logger.info(f"    {i+1}. {p.name} - {p.role}")
        logger.info(f"{'#'*60}")


def _safe_params(params: Dict) -> Dict:
    """安全序列化参数（截断过长内容）"""
    safe = {}
    for k, v in params.items():
        if isinstance(v, str) and len(v) > 500:
            safe[k] = v[:500] + "...[truncated]"
        else:
            safe[k] = v
    return safe


def _brief_params(params: Dict) -> str:
    """简短显示参数"""
    parts = []
    for k, v in params.items():
        if isinstance(v, str) and len(v) > 60:
            parts.append(f"{k}='{v[:60]}...'")
        else:
            parts.append(f"{k}={v!r}")
    return ", ".join(parts) if parts else ""
