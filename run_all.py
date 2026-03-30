#!/usr/bin/env python3
"""
LLM Agent Evaluation Harness - 完整运行入口
============================================

一键运行所有评估场景：
1. 单 Agent 评估 (Web 浏览器 Agent)
2. 双 Agent 协作 (代码编写 + 测试审查)
3. 多 Agent 协作流水线 (架构师 + 文档师 + 测试师)
4. 制品输出到磁盘

用法:
    python run_all.py           # 运行所有场景
    python run_all.py --web     # 仅运行 Web 场景
    python run_all.py --code    # 仅运行代码场景
    python run_all.py --collab  # 仅运行多 Agent 协作
    python run_all.py --test    # 仅运行测试套件
"""

import sys
import os
import json
import logging
import argparse
from pathlib import Path

# 确保项目根目录在 path 中
ROOT_DIR = Path(__file__).parent
sys.path.insert(0, str(ROOT_DIR))

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════
#  场景 1: Web Agent 评估 (模拟浏览器购票)
# ═══════════════════════════════════════════════════════════════

def run_web_scenario():
    """Web Agent 在模拟浏览器环境中完成购票任务"""
    from harness_project.harness import AgentEvaluationHarness
    from harness_project.agents.web_agent import MockWebAgent
    from harness_project.environments.web_env import MockWebEnvironment
    from harness_project.validators.web_validator import WebValidator

    print("\n" + "=" * 70)
    print("  SCENARIO 1: Web Agent - Flight Ticket Booking")
    print("  场景 1: Web 智能体 - 模拟浏览器购票")
    print("=" * 70)

    env = MockWebEnvironment()
    agent = MockWebAgent()
    harness = AgentEvaluationHarness(agent, env, max_steps=10)
    validator = WebValidator(expected_tickets=1, expected_balance=700)

    result = harness.evaluate(
        "Navigate to the flight booking site and buy a ticket.",
        validator,
    )

    print(f"\n  Result: {'PASS' if result.success else 'FAIL'}")
    print(f"  Score: {result.score}/100")
    print(f"  Steps: {result.metadata['trace_length']}")
    print(f"  Final State: {result.metadata['final_state']}")

    # 输出 Trace
    print(f"\n  Execution Trace:")
    for entry in result.trace:
        thought = entry.action.get("thought", "")
        tool = entry.action.get("tool", "")
        print(f"    Step {entry.step}: [{tool}] {thought}")

    return result


# ═══════════════════════════════════════════════════════════════
#  场景 2: 双 Agent 协作 (Coder + Reviewer)
# ═══════════════════════════════════════════════════════════════

def run_code_scenario():
    """Coder Agent 编写代码，Reviewer Agent 测试验证"""
    from harness_project.harness import AgentEvaluationHarness
    from harness_project.agents.code_agent import CodeAgent
    from harness_project.agents.review_agent import ReviewAgent
    from harness_project.environments.code_env import CodeEnvironment
    from harness_project.validators.code_validator import CodeValidator

    print("\n" + "=" * 70)
    print("  SCENARIO 2: Dual Agent - Code Writing & Review")
    print("  场景 2: 双智能体 - 代码编写 + 测试审查")
    print("=" * 70)

    env = CodeEnvironment()
    coder = CodeAgent(filename="app.py", content="print('hello world')")
    reviewer = ReviewAgent(filename="app.py")

    harness = AgentEvaluationHarness([coder, reviewer], env, max_steps=5)
    validator = CodeValidator(expected_file="app.py", expected_content="hello")

    result = harness.evaluate(
        "Write a hello world program and verify it works.",
        validator,
    )

    print(f"\n  Result: {'PASS' if result.success else 'FAIL'}")
    print(f"  Score: {result.score}/100")
    print(f"  Steps: {result.metadata['trace_length']}")
    print(f"  Files in sandbox: {list(result.metadata['final_state']['files'].keys())}")

    print(f"\n  Execution Trace:")
    for entry in result.trace:
        thought = entry.action.get("thought", "")
        tool = entry.action.get("tool", "")
        print(f"    Step {entry.step}: [{tool}] {thought}")

    return result


# ═══════════════════════════════════════════════════════════════
#  场景 3: 多 Agent 协作流水线 (架构师 + 文档师 + 测试师)
# ═══════════════════════════════════════════════════════════════

def run_collaboration_scenario():
    """三个 Agent 分工协作：设计架构、编写文档、编写并运行测试"""
    from harness_project.collaboration.workspace import SharedWorkspace
    from harness_project.collaboration.environment import CollaborationEnvironment
    from harness_project.collaboration.agents import ArchitectAgent, DocAgent, TestAgent
    from harness_project.collaboration.orchestrator import (
        CollaborationOrchestrator, AgentPhase,
    )
    from harness_project.collaboration.validator import CollaborationValidator

    print("\n" + "=" * 70)
    print("  SCENARIO 3: Multi-Agent Collaboration Pipeline")
    print("  场景 3: 多智能体协作流水线 (架构师 + 文档师 + 测试师)")
    print("=" * 70)

    # 初始化
    workspace = SharedWorkspace()
    env = CollaborationEnvironment(workspace)

    architect = ArchitectAgent()
    doc_writer = DocAgent()
    test_writer = TestAgent()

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

    orchestrator = CollaborationOrchestrator(env, timeout=60)
    task = (
        "Design and implement an LLM Agent Evaluation Harness. "
        "The harness should include: a sandbox environment for safe execution, "
        "a task runner to drive agent evaluation, a trace logger for debugging, "
        "and an evaluator to score agent performance."
    )

    result = orchestrator.run(phases, task)

    # 验证
    validator = CollaborationValidator()
    validation = validator.validate(result.workspace_state)

    # 输出结果
    print(f"\n  {result.summary}")

    print(f"\n  {'─' * 50}")
    print(f"  Validator Score: {validation['score']}/100")
    print(f"  Validator Pass: {'YES' if validation['success'] else 'NO'}")
    print(f"\n  Dimension Scores:")
    for dim, score in validation["dimension_scores"].items():
        print(f"    {dim}: {score}/100")
    print(f"\n  Elapsed: {result.elapsed_seconds}s")

    # 输出制品到磁盘
    output_dir = ROOT_DIR / "output" / "collaboration_artifacts"
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n  {'─' * 50}")
    print(f"  Writing artifacts to disk: {output_dir}")

    for name, art in workspace.artifacts.items():
        filepath = output_dir / name
        filepath.write_text(art.content, encoding="utf-8")
        print(f"    [{art.artifact_type.value:>15}] {name} ({len(art.content)} chars)")

    # 输出 trace 到 JSON
    trace_path = output_dir / "_trace.json"
    trace_path.write_text(
        json.dumps(result.trace, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"    [{'trace':>15}] _trace.json ({len(result.trace)} steps)")

    # 输出评估报告
    report_path = output_dir / "_evaluation_report.json"
    report_data = {
        "orchestrator_score": result.total_score,
        "orchestrator_pass": result.success,
        "validator_score": validation["score"],
        "validator_pass": validation["success"],
        "dimension_scores": validation["dimension_scores"],
        "artifacts_produced": result.workspace_state.get("artifact_count", 0),
        "total_trace_steps": len(result.trace),
        "elapsed_seconds": result.elapsed_seconds,
        "phase_summary": result.phase_results,
    }
    report_path.write_text(
        json.dumps(report_data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"    [{'report':>15}] _evaluation_report.json")

    return result, validation


# ═══════════════════════════════════════════════════════════════
#  场景 4: 运行测试套件
# ═══════════════════════════════════════════════════════════════

def run_tests():
    """运行全部 pytest 测试"""
    import pytest

    print("\n" + "=" * 70)
    print("  SCENARIO 4: Running Test Suite")
    print("  场景 4: 运行测试套件")
    print("=" * 70)

    test_dir = str(ROOT_DIR / "harness_project" / "tests")
    exit_code = pytest.main([test_dir, "-v", "--tb=short", "-q"])

    return exit_code == 0


# ═══════════════════════════════════════════════════════════════
#  主入口
# ═══════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description="LLM Agent Evaluation Harness - 完整运行入口"
    )
    parser.add_argument("--web", action="store_true", help="运行 Web Agent 场景")
    parser.add_argument("--code", action="store_true", help="运行代码编写场景")
    parser.add_argument("--collab", action="store_true", help="运行多 Agent 协作场景")
    parser.add_argument("--test", action="store_true", help="运行测试套件")
    args = parser.parse_args()

    # 如果没有指定参数，运行所有场景
    run_all = not any([args.web, args.code, args.collab, args.test])

    print("\n" + "#" * 70)
    print("  LLM AGENT EVALUATION HARNESS")
    print("  大语言模型智能体评估框架")
    print("#" * 70)

    results = {}

    if run_all or args.web:
        r = run_web_scenario()
        results["web"] = r.success

    if run_all or args.code:
        r = run_code_scenario()
        results["code"] = r.success

    if run_all or args.collab:
        r, v = run_collaboration_scenario()
        results["collaboration"] = v["success"]

    if run_all or args.test:
        ok = run_tests()
        results["tests"] = ok

    # 总结
    print("\n" + "#" * 70)
    print("  FINAL SUMMARY - 最终汇总")
    print("#" * 70)

    all_pass = True
    for name, passed in results.items():
        status = "PASS" if passed else "FAIL"
        print(f"  {name:>20}: {status}")
        if not passed:
            all_pass = False

    if all_pass:
        print(f"\n  ALL SCENARIOS PASSED!")
    else:
        print(f"\n  SOME SCENARIOS FAILED - check details above.")

    print("#" * 70 + "\n")

    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
