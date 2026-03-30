"""Multi-Agent Collaboration Demo - 多智能体协作演示

运行完整的多 Agent 协作流程：
1. 架构 Agent 设计系统并编写核心代码
2. 文档 Agent 根据架构和代码编写文档
3. 测试 Agent 编写测试并运行验证

最终由 Validator 对整体产出进行多维度评分。
"""

import logging
import json
import sys
import os

# 确保能导入 harness_project
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from harness_project.collaboration.workspace import SharedWorkspace
from harness_project.collaboration.environment import CollaborationEnvironment
from harness_project.collaboration.agents import ArchitectAgent, DocAgent, TestAgent
from harness_project.collaboration.orchestrator import (
    CollaborationOrchestrator, AgentPhase
)
from harness_project.collaboration.validator import CollaborationValidator

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
)
logger = logging.getLogger(__name__)


def run_collaboration_demo():
    """运行多 Agent 协作演示"""

    print("\n" + "=" * 70)
    print("  LLM AGENT EVALUATION HARNESS - MULTI-AGENT COLLABORATION DEMO")
    print("  多智能体协作评估框架演示")
    print("=" * 70)

    # ── 1. 初始化共享工作区和环境 ──
    workspace = SharedWorkspace()
    env = CollaborationEnvironment(workspace)

    # ── 2. 创建三个专业 Agent ──
    architect = ArchitectAgent()
    doc_writer = DocAgent()
    test_writer = TestAgent()

    # ── 3. 定义协作阶段 ──
    phases = [
        AgentPhase(
            agent=architect,
            name="ArchitectAgent",
            role="系统架构师 - 设计架构、编写核心代码",
            max_steps=10,
        ),
        AgentPhase(
            agent=doc_writer,
            name="DocAgent",
            role="文档工程师 - 撰写API文档和使用指南",
            max_steps=10,
        ),
        AgentPhase(
            agent=test_writer,
            name="TestAgent",
            role="测试工程师 - 编写测试用例并运行验证",
            max_steps=12,
        ),
    ]

    # ── 4. 创建编排器并运行 ──
    orchestrator = CollaborationOrchestrator(env, timeout=60)
    task = (
        "Design and implement an LLM Agent Evaluation Harness. "
        "The harness should include: a sandbox environment for safe execution, "
        "a task runner to drive agent evaluation, a trace logger for debugging, "
        "and an evaluator to score agent performance."
    )

    result = orchestrator.run(phases, task)

    # ── 5. 验证评估 ──
    print("\n" + "=" * 70)
    print("  VALIDATION PHASE - 成果验证")
    print("=" * 70)

    validator = CollaborationValidator()
    validation = validator.validate(result.workspace_state)

    # ── 6. 输出最终结果 ──
    print("\n" + "#" * 70)
    print("  FINAL RESULTS - 最终评估结果")
    print("#" * 70)

    print(f"\n{result.summary}")

    print(f"\n{'─'*40}")
    print(f"  Validator Score: {validation['score']}/100")
    print(f"  Validator Pass: {'YES' if validation['success'] else 'NO'}")
    print(f"\n  Dimension Scores:")
    for dim, score in validation["dimension_scores"].items():
        print(f"    {dim}: {score}/100")

    print(f"\n  Details:")
    for line in validation["details"].split("\n"):
        print(f"    {line}")

    print(f"\n  Elapsed: {result.elapsed_seconds}s")
    print(f"  Total Trace Steps: {len(result.trace)}")

    # ── 7. 展示工作区制品 ──
    print(f"\n{'─'*40}")
    print("  Workspace Artifacts (工作区制品):")
    for name, info in result.workspace_state.get("artifact_contents", {}).items():
        print(f"    [{info['type']:>15}] {name} (by {info['author']}, v{info['version']}, {info['content_length']} chars)")

    # ── 8. 展示 Deep Trace ──
    print(f"\n{'─'*40}")
    print("  Deep Trace (完整执行追踪):")
    for entry in result.trace:
        agent = entry["agent"]
        step = entry["step"]
        thought = entry["thought"][:80]
        tool = entry["tool"]
        res = entry.get("result", "")[:80]
        print(f"    [{agent}#{step}] {thought}")
        print(f"      -> {tool} => {res}")

    print(f"\n{'='*70}")
    print(f"  Demo Complete! {'ALL PASSED' if validation['success'] else 'NEEDS IMPROVEMENT'}")
    print(f"{'='*70}\n")

    return result, validation


if __name__ == "__main__":
    run_collaboration_demo()
