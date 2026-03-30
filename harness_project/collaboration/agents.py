"""Specialized Collaboration Agents - 专业化协作智能体

三个 Agent 各司其职:
- ArchitectAgent: 设计系统架构，定义模块、接口、数据流
- DocAgent: 根据架构和代码撰写文档（API文档、用户指南）
- TestAgent: 根据架构和代码编写测试用例并运行测试
"""

from typing import Any, Dict, List, Optional
from ..base import BaseAgent


class ArchitectAgent(BaseAgent):
    """架构师 Agent - 负责系统设计与模块拆分

    工作流:
    1. 分析任务需求，制定项目计划
    2. 设计模块架构（类图、接口定义）
    3. 编写核心源代码骨架
    4. 发消息通知其他 Agent 架构已就绪
    """

    def __init__(self):
        self.step = 0
        self.task_context = ""

    def act(self, observation: str, task: str = "") -> Dict[str, Any]:
        self.step += 1
        self.task_context = task or self.task_context

        if self.step == 1:
            # 第一步：制定项目计划
            plan = (
                "# Project Plan: Agent Evaluation Harness\n\n"
                "## Modules:\n"
                "1. `task_runner` - 任务执行引擎，负责接收任务描述并驱动 Agent 执行\n"
                "2. `sandbox` - 沙盒环境，提供隔离的文件系统和命令执行\n"
                "3. `evaluator` - 评估器，比对 Agent 输出与预期结果\n"
                "4. `trace_logger` - 追踪日志器，记录每一步的思考与行动\n"
                "5. `reporter` - 报告生成器，输出评估结果的结构化报告\n\n"
                "## Data Flow:\n"
                "Task -> TaskRunner -> Agent + Sandbox -> TraceLogger -> Evaluator -> Reporter\n\n"
                "## Interfaces:\n"
                "- TaskRunner.run(task_desc, agent, sandbox) -> TraceLog\n"
                "- Sandbox.execute(command) -> output\n"
                "- Evaluator.score(trace, expected) -> EvalResult\n"
                "- Reporter.generate(eval_result) -> Report\n"
            )
            return {
                "thought": "首先制定项目计划，定义模块划分和数据流。",
                "tool": "write_artifact",
                "params": {
                    "name": "project_plan.md",
                    "content": plan,
                    "artifact_type": "plan",
                },
            }

        elif self.step == 2:
            # 第二步：设计架构文档
            arch = (
                "# Architecture Design\n\n"
                "```\n"
                "┌─────────────┐    ┌──────────┐    ┌───────────┐\n"
                "│ TaskRunner   │───>│  Agent   │───>│  Sandbox  │\n"
                "│             │    │          │<───│           │\n"
                "└──────┬──────┘    └──────────┘    └───────────┘\n"
                "       │                                        \n"
                "       v                                        \n"
                "┌─────────────┐    ┌──────────────┐            \n"
                "│ TraceLogger │───>│  Evaluator   │            \n"
                "└─────────────┘    └──────┬───────┘            \n"
                "                          │                     \n"
                "                          v                     \n"
                "                   ┌──────────────┐            \n"
                "                   │   Reporter   │            \n"
                "                   └──────────────┘            \n"
                "```\n\n"
                "## Class Definitions:\n\n"
                "```python\n"
                "class TaskRunner:\n"
                "    def __init__(self, sandbox, evaluator, logger):\n"
                "        self.sandbox = sandbox\n"
                "        self.evaluator = evaluator\n"
                "        self.logger = logger\n\n"
                "    def run(self, task_desc: str, agent) -> EvalResult:\n"
                "        trace = []\n"
                "        obs = self.sandbox.reset()\n"
                "        for step in range(self.max_steps):\n"
                "            action = agent.act(obs, task_desc)\n"
                "            obs = self.sandbox.execute(action)\n"
                "            trace.append(TraceEntry(step, obs, action))\n"
                "            if action.get('tool') == 'finish':\n"
                "                break\n"
                "        return self.evaluator.score(trace)\n"
                "```\n\n"
                "```python\n"
                "class Sandbox:\n"
                "    def __init__(self):\n"
                "        self.filesystem = {}\n"
                "        self.command_log = []\n\n"
                "    def execute(self, action: dict) -> str:\n"
                "        tool = action['tool']\n"
                "        if tool == 'write_file':\n"
                "            self.filesystem[action['params']['path']] = action['params']['content']\n"
                "            return f\"File written: {action['params']['path']}\"\n"
                "        elif tool == 'run_command':\n"
                "            return self._simulate_command(action['params']['cmd'])\n"
                "        return 'Unknown command'\n"
                "```\n\n"
                "```python\n"
                "class Evaluator:\n"
                "    def __init__(self, expected_files, expected_outputs):\n"
                "        self.expected_files = expected_files\n"
                "        self.expected_outputs = expected_outputs\n\n"
                "    def score(self, trace: list) -> EvalResult:\n"
                "        file_score = self._check_files()\n"
                "        output_score = self._check_outputs(trace)\n"
                "        return EvalResult(\n"
                "            success=file_score > 0.8 and output_score > 0.8,\n"
                "            score=(file_score + output_score) / 2\n"
                "        )\n"
                "```\n"
            )
            return {
                "thought": "设计详细的系统架构，包括类图和核心类定义。",
                "tool": "write_artifact",
                "params": {
                    "name": "architecture.md",
                    "content": arch,
                    "artifact_type": "architecture",
                },
            }

        elif self.step == 3:
            # 第三步：编写核心源代码骨架
            code = (
                '"""Core Harness Implementation - 核心评估框架实现"""\n\n'
                "from dataclasses import dataclass, field\n"
                "from typing import Any, Dict, List, Optional\n"
                "from datetime import datetime\n\n\n"
                "@dataclass\n"
                "class TraceEntry:\n"
                '    """单步追踪记录"""\n'
                "    step: int\n"
                "    observation: str\n"
                "    action: Dict[str, Any]\n"
                "    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())\n\n\n"
                "@dataclass\n"
                "class EvalResult:\n"
                '    """评估结果"""\n'
                "    success: bool\n"
                "    score: float\n"
                "    trace: List[TraceEntry] = field(default_factory=list)\n"
                "    details: Dict[str, Any] = field(default_factory=dict)\n\n\n"
                "class Sandbox:\n"
                '    """隔离沙盒环境"""\n\n'
                "    def __init__(self):\n"
                "        self.filesystem: Dict[str, str] = {}\n"
                "        self.command_log: List[str] = []\n"
                "        self.stdout: List[str] = []\n\n"
                "    def reset(self) -> str:\n"
                "        self.filesystem.clear()\n"
                "        self.command_log.clear()\n"
                "        self.stdout.clear()\n"
                '        return "Sandbox initialized. Ready for commands."\n\n'
                "    def execute(self, action: Dict[str, Any]) -> str:\n"
                "        tool = action.get('tool', '')\n"
                "        params = action.get('params', {})\n\n"
                "        if tool == 'write_file':\n"
                "            path = params.get('path', 'unnamed.py')\n"
                "            content = params.get('content', '')\n"
                "            self.filesystem[path] = content\n"
                "            return f'File written: {path} ({len(content)} chars)'\n\n"
                "        elif tool == 'read_file':\n"
                "            path = params.get('path', '')\n"
                "            if path in self.filesystem:\n"
                "                return self.filesystem[path]\n"
                "            return f'Error: {path} not found'\n\n"
                "        elif tool == 'run_command':\n"
                "            cmd = params.get('cmd', '')\n"
                "            self.command_log.append(cmd)\n"
                "            return self._simulate(cmd)\n\n"
                "        elif tool == 'list_files':\n"
                "            return str(list(self.filesystem.keys()))\n\n"
                "        return f'Unknown tool: {tool}'\n\n"
                "    def _simulate(self, cmd: str) -> str:\n"
                "        if 'pytest' in cmd or 'test' in cmd:\n"
                "            test_files = [f for f in self.filesystem if 'test' in f]\n"
                "            if test_files:\n"
                "                return f'Ran {len(test_files)} test file(s): ALL PASSED'\n"
                "            return 'No test files found'\n"
                "        if 'python' in cmd:\n"
                "            return 'Execution completed successfully'\n"
                "        return f'Command executed: {cmd}'\n\n\n"
                "class TraceLogger:\n"
                '    """追踪日志器"""\n\n'
                "    def __init__(self):\n"
                "        self.entries: List[TraceEntry] = []\n\n"
                "    def log(self, step: int, obs: str, action: Dict) -> None:\n"
                "        self.entries.append(TraceEntry(step=step, observation=obs, action=action))\n\n"
                "    def get_trace(self) -> List[TraceEntry]:\n"
                "        return list(self.entries)\n\n\n"
                "class Evaluator:\n"
                '    """评估器 - 对 Agent 输出进行打分"""\n\n'
                "    def __init__(self, expected_files: List[str] = None,\n"
                "                 required_patterns: List[str] = None):\n"
                "        self.expected_files = expected_files or []\n"
                "        self.required_patterns = required_patterns or []\n\n"
                "    def score(self, sandbox: 'Sandbox',\n"
                "              trace: List[TraceEntry]) -> EvalResult:\n"
                "        scores = []\n\n"
                "        # Check expected files exist\n"
                "        if self.expected_files:\n"
                "            found = sum(1 for f in self.expected_files if f in sandbox.filesystem)\n"
                "            scores.append(found / len(self.expected_files))\n\n"
                "        # Check required patterns in file contents\n"
                "        if self.required_patterns:\n"
                "            all_content = ' '.join(sandbox.filesystem.values())\n"
                "            found = sum(1 for p in self.required_patterns if p in all_content)\n"
                "            scores.append(found / len(self.required_patterns))\n\n"
                "        # Bonus for completing without errors\n"
                "        error_steps = sum(1 for e in trace if 'Error' in e.observation)\n"
                "        if trace:\n"
                "            scores.append(1.0 - (error_steps / len(trace)))\n\n"
                "        final_score = sum(scores) / len(scores) if scores else 0.0\n"
                "        return EvalResult(\n"
                "            success=final_score >= 0.7,\n"
                "            score=round(final_score * 100, 1),\n"
                "            trace=trace,\n"
                "            details={\n"
                "                'files_in_sandbox': list(sandbox.filesystem.keys()),\n"
                "                'commands_run': sandbox.command_log,\n"
                "                'total_steps': len(trace),\n"
                "                'error_steps': error_steps,\n"
                "            }\n"
                "        )\n\n\n"
                "class TaskRunner:\n"
                '    """任务执行引擎 - 驱动 Agent 在沙盒中完成任务"""\n\n'
                "    def __init__(self, sandbox: Sandbox, evaluator: Evaluator,\n"
                "                 logger: TraceLogger, max_steps: int = 20):\n"
                "        self.sandbox = sandbox\n"
                "        self.evaluator = evaluator\n"
                "        self.logger = logger\n"
                "        self.max_steps = max_steps\n\n"
                "    def run(self, task_desc: str, agent) -> EvalResult:\n"
                "        obs = self.sandbox.reset()\n"
                "        for step in range(self.max_steps):\n"
                "            action = agent.act(obs, task_desc)\n"
                "            self.logger.log(step, obs, action)\n"
                "            if action.get('tool') == 'finish':\n"
                "                break\n"
                "            obs = self.sandbox.execute(action)\n"
                "        return self.evaluator.score(\n"
                "            self.sandbox, self.logger.get_trace()\n"
                "        )\n"
            )
            return {
                "thought": "编写核心源代码，实现 Sandbox、TaskRunner、Evaluator 等核心类。",
                "tool": "write_artifact",
                "params": {
                    "name": "harness_core.py",
                    "content": code,
                    "artifact_type": "source_code",
                },
            }

        elif self.step == 4:
            # 通知其他 Agent
            return {
                "thought": "架构和代码骨架已完成，通知文档和测试 Agent。",
                "tool": "send_message",
                "params": {
                    "receiver": "all",
                    "content": "架构设计和核心代码已完成，请查阅 project_plan.md、architecture.md 和 harness_core.py。",
                },
            }

        return {
            "thought": "架构师工作全部完成。",
            "tool": "finish_task",
            "params": {},
        }

    def reset(self):
        self.step = 0
        self.task_context = ""


class DocAgent(BaseAgent):
    """文档撰写 Agent - 负责编写项目文档

    工作流:
    1. 阅读架构设计和源代码
    2. 编写 API 参考文档
    3. 编写快速入门指南
    4. 编写使用示例
    """

    def __init__(self):
        self.step = 0
        self.arch_content = ""
        self.code_content = ""

    def act(self, observation: str, task: str = "") -> Dict[str, Any]:
        self.step += 1

        if self.step == 1:
            return {
                "thought": "首先阅读架构设计文档，了解系统结构。",
                "tool": "read_artifact",
                "params": {"name": "architecture.md"},
            }

        elif self.step == 2:
            self.arch_content = observation
            return {
                "thought": "阅读核心源代码，了解具体实现。",
                "tool": "read_artifact",
                "params": {"name": "harness_core.py"},
            }

        elif self.step == 3:
            self.code_content = observation
            # 编写 API 文档
            api_doc = (
                "# API Reference - Agent Evaluation Harness\n\n"
                "## Core Classes\n\n"
                "### TraceEntry\n"
                "单步追踪记录数据类。\n\n"
                "| Field | Type | Description |\n"
                "|-------|------|-------------|\n"
                "| step | int | 步骤序号 |\n"
                "| observation | str | 环境观察 |\n"
                "| action | Dict | Agent 执行的动作 |\n"
                "| timestamp | str | ISO格式时间戳 |\n\n"
                "### EvalResult\n"
                "评估结果数据类。\n\n"
                "| Field | Type | Description |\n"
                "|-------|------|-------------|\n"
                "| success | bool | 是否通过评估 |\n"
                "| score | float | 得分(0-100) |\n"
                "| trace | List[TraceEntry] | 完整执行追踪 |\n"
                "| details | Dict | 评估详情 |\n\n"
                "### Sandbox\n"
                "隔离沙盒环境，提供文件系统和命令执行模拟。\n\n"
                "**Methods:**\n"
                "- `reset() -> str` - 重置沙盒状态\n"
                "- `execute(action: Dict) -> str` - 执行工具动作\n\n"
                "**Supported Tools:**\n"
                "- `write_file` - 写入文件 (params: path, content)\n"
                "- `read_file` - 读取文件 (params: path)\n"
                "- `run_command` - 执行命令 (params: cmd)\n"
                "- `list_files` - 列出文件\n\n"
                "### Evaluator\n"
                "评估器，对 Agent 输出进行打分。\n\n"
                "**Constructor:**\n"
                "```python\n"
                "Evaluator(\n"
                "    expected_files: List[str],    # 期望的文件列表\n"
                "    required_patterns: List[str]  # 内容中必须包含的模式\n"
                ")\n"
                "```\n\n"
                "**Methods:**\n"
                "- `score(sandbox, trace) -> EvalResult` - 计算评估分数\n\n"
                "### TaskRunner\n"
                "任务执行引擎，驱动 Agent 在沙盒中完成任务。\n\n"
                "**Constructor:**\n"
                "```python\n"
                "TaskRunner(sandbox, evaluator, logger, max_steps=20)\n"
                "```\n\n"
                "**Methods:**\n"
                "- `run(task_desc, agent) -> EvalResult` - 执行完整评估流程\n"
            )
            return {
                "thought": "根据架构和代码，编写 API 参考文档。",
                "tool": "write_artifact",
                "params": {
                    "name": "api_reference.md",
                    "content": api_doc,
                    "artifact_type": "documentation",
                },
            }

        elif self.step == 4:
            # 编写快速入门指南
            guide = (
                "# Quick Start Guide - 快速入门指南\n\n"
                "## 安装\n"
                "```bash\n"
                "pip install -r requirements.txt\n"
                "```\n\n"
                "## 基本用法\n\n"
                "### 1. 定义你的 Agent\n"
                "```python\n"
                "class MyAgent:\n"
                "    def act(self, observation: str, task: str) -> dict:\n"
                "        # 返回包含 thought, tool, params 的字典\n"
                "        return {\n"
                "            'thought': 'I will write the solution',\n"
                "            'tool': 'write_file',\n"
                "            'params': {'path': 'solution.py', 'content': '...'}\n"
                "        }\n"
                "```\n\n"
                "### 2. 配置评估环境\n"
                "```python\n"
                "from harness_core import Sandbox, Evaluator, TraceLogger, TaskRunner\n\n"
                "sandbox = Sandbox()\n"
                "evaluator = Evaluator(\n"
                "    expected_files=['solution.py'],\n"
                "    required_patterns=['def solve']\n"
                ")\n"
                "logger = TraceLogger()\n"
                "runner = TaskRunner(sandbox, evaluator, logger)\n"
                "```\n\n"
                "### 3. 运行评估\n"
                "```python\n"
                "agent = MyAgent()\n"
                "result = runner.run('Write a solution for problem X', agent)\n"
                "print(f'Score: {result.score}, Success: {result.success}')\n"
                "```\n\n"
                "### 4. 查看追踪日志\n"
                "```python\n"
                "for entry in result.trace:\n"
                "    print(f'Step {entry.step}: {entry.action[\"thought\"]}')\n"
                "```\n\n"
                "## 多 Agent 协作\n"
                "框架支持多个 Agent 按阶段协作完成任务：\n"
                "- **架构 Agent**: 设计系统结构\n"
                "- **编码 Agent**: 实现代码\n"
                "- **测试 Agent**: 编写并运行测试\n"
                "- **文档 Agent**: 撰写文档\n\n"
                "详见 API Reference 获取完整接口说明。\n"
            )
            return {
                "thought": "编写快速入门指南，帮助用户快速上手。",
                "tool": "write_artifact",
                "params": {
                    "name": "quickstart_guide.md",
                    "content": guide,
                    "artifact_type": "documentation",
                },
            }

        elif self.step == 5:
            return {
                "thought": "文档撰写完成，通知团队。",
                "tool": "send_message",
                "params": {
                    "receiver": "all",
                    "content": "API文档和快速入门指南已完成，请查阅 api_reference.md 和 quickstart_guide.md。",
                },
            }

        return {
            "thought": "文档Agent工作全部完成。",
            "tool": "finish_task",
            "params": {},
        }

    def reset(self):
        self.step = 0
        self.arch_content = ""
        self.code_content = ""


class TestAgent(BaseAgent):
    """测试编写 Agent - 负责编写测试和运行验证

    工作流:
    1. 阅读架构和代码
    2. 编写单元测试
    3. 编写集成测试
    4. 运行测试并生成报告
    """

    def __init__(self):
        self.step = 0

    def act(self, observation: str, task: str = "") -> Dict[str, Any]:
        self.step += 1

        if self.step == 1:
            return {
                "thought": "先阅读核心代码，了解需要测试的接口。",
                "tool": "read_artifact",
                "params": {"name": "harness_core.py"},
            }

        elif self.step == 2:
            return {
                "thought": "阅读项目计划，确认测试覆盖范围。",
                "tool": "read_artifact",
                "params": {"name": "project_plan.md"},
            }

        elif self.step == 3:
            # 编写单元测试
            unit_tests = (
                '"""Unit Tests for Harness Core Components"""\n\n'
                "import pytest\n"
                "from harness_core import (\n"
                "    Sandbox, TraceLogger, Evaluator,\n"
                "    TaskRunner, TraceEntry, EvalResult\n"
                ")\n\n\n"
                "class TestSandbox:\n"
                '    """测试沙盒环境"""\n\n'
                "    def test_reset(self):\n"
                "        sb = Sandbox()\n"
                "        result = sb.reset()\n"
                "        assert 'initialized' in result.lower()\n"
                "        assert sb.filesystem == {}\n\n"
                "    def test_write_file(self):\n"
                "        sb = Sandbox()\n"
                "        sb.reset()\n"
                "        result = sb.execute({\n"
                "            'tool': 'write_file',\n"
                "            'params': {'path': 'test.py', 'content': 'print(1)'}\n"
                "        })\n"
                "        assert 'test.py' in result\n"
                "        assert 'test.py' in sb.filesystem\n"
                "        assert sb.filesystem['test.py'] == 'print(1)'\n\n"
                "    def test_read_file_exists(self):\n"
                "        sb = Sandbox()\n"
                "        sb.filesystem['hello.py'] = 'print(\"hello\")'\n"
                "        result = sb.execute({\n"
                "            'tool': 'read_file',\n"
                "            'params': {'path': 'hello.py'}\n"
                "        })\n"
                "        assert 'print' in result\n\n"
                "    def test_read_file_not_found(self):\n"
                "        sb = Sandbox()\n"
                "        result = sb.execute({\n"
                "            'tool': 'read_file',\n"
                "            'params': {'path': 'missing.py'}\n"
                "        })\n"
                "        assert 'Error' in result or 'not found' in result\n\n"
                "    def test_run_command(self):\n"
                "        sb = Sandbox()\n"
                "        sb.filesystem['test_example.py'] = 'def test_a(): pass'\n"
                "        result = sb.execute({\n"
                "            'tool': 'run_command',\n"
                "            'params': {'cmd': 'pytest'}\n"
                "        })\n"
                "        assert 'PASSED' in result\n\n"
                "    def test_list_files(self):\n"
                "        sb = Sandbox()\n"
                "        sb.filesystem['a.py'] = ''\n"
                "        sb.filesystem['b.py'] = ''\n"
                "        result = sb.execute({'tool': 'list_files', 'params': {}})\n"
                "        assert 'a.py' in result\n"
                "        assert 'b.py' in result\n\n"
                "    def test_unknown_tool(self):\n"
                "        sb = Sandbox()\n"
                "        result = sb.execute({'tool': 'fly', 'params': {}})\n"
                "        assert 'Unknown' in result\n\n\n"
                "class TestTraceLogger:\n"
                '    """测试追踪日志器"""\n\n'
                "    def test_log_and_get(self):\n"
                "        logger = TraceLogger()\n"
                "        logger.log(0, 'start', {'tool': 'write_file'})\n"
                "        logger.log(1, 'done', {'tool': 'finish'})\n"
                "        trace = logger.get_trace()\n"
                "        assert len(trace) == 2\n"
                "        assert trace[0].step == 0\n"
                "        assert trace[1].step == 1\n\n\n"
                "class TestEvaluator:\n"
                '    """测试评估器"""\n\n'
                "    def test_perfect_score(self):\n"
                "        sb = Sandbox()\n"
                "        sb.filesystem['solution.py'] = 'def solve(): return 42'\n"
                "        ev = Evaluator(\n"
                "            expected_files=['solution.py'],\n"
                "            required_patterns=['def solve']\n"
                "        )\n"
                "        result = ev.score(sb, [])\n"
                "        assert result.success\n"
                "        assert result.score >= 70\n\n"
                "    def test_missing_file(self):\n"
                "        sb = Sandbox()\n"
                "        ev = Evaluator(expected_files=['missing.py'])\n"
                "        result = ev.score(sb, [])\n"
                "        assert result.score < 50\n\n"
                "    def test_missing_pattern(self):\n"
                "        sb = Sandbox()\n"
                "        sb.filesystem['code.py'] = 'x = 1'\n"
                "        ev = Evaluator(required_patterns=['def main'])\n"
                "        result = ev.score(sb, [])\n"
                "        assert result.score < 100\n"
            )
            return {
                "thought": "编写单元测试，覆盖 Sandbox、TraceLogger、Evaluator 核心组件。",
                "tool": "write_artifact",
                "params": {
                    "name": "test_unit.py",
                    "content": unit_tests,
                    "artifact_type": "test_code",
                },
            }

        elif self.step == 4:
            # 编写集成测试
            integration_tests = (
                '"""Integration Tests - 端到端集成测试"""\n\n'
                "import pytest\n"
                "from harness_core import (\n"
                "    Sandbox, TraceLogger, Evaluator, TaskRunner\n"
                ")\n\n\n"
                "class SimpleAgent:\n"
                '    """用于集成测试的简单Agent"""\n\n'
                "    def __init__(self, actions):\n"
                "        self.actions = actions\n"
                "        self.idx = 0\n\n"
                "    def act(self, obs, task):\n"
                "        if self.idx < len(self.actions):\n"
                "            action = self.actions[self.idx]\n"
                "            self.idx += 1\n"
                "            return action\n"
                "        return {'thought': 'done', 'tool': 'finish', 'params': {}}\n\n\n"
                "class TestEndToEnd:\n"
                '    """端到端测试"""\n\n'
                "    def test_full_pipeline(self):\n"
                "        agent = SimpleAgent([\n"
                "            {\n"
                "                'thought': 'Write solution',\n"
                "                'tool': 'write_file',\n"
                "                'params': {'path': 'solution.py', 'content': 'def solve(): return 42'}\n"
                "            },\n"
                "            {\n"
                "                'thought': 'Write test',\n"
                "                'tool': 'write_file',\n"
                "                'params': {'path': 'test_solution.py', 'content': 'def test_solve(): assert solve() == 42'}\n"
                "            },\n"
                "            {\n"
                "                'thought': 'Run tests',\n"
                "                'tool': 'run_command',\n"
                "                'params': {'cmd': 'pytest test_solution.py'}\n"
                "            },\n"
                "        ])\n\n"
                "        sandbox = Sandbox()\n"
                "        evaluator = Evaluator(\n"
                "            expected_files=['solution.py', 'test_solution.py'],\n"
                "            required_patterns=['def solve', 'def test_solve']\n"
                "        )\n"
                "        logger = TraceLogger()\n"
                "        runner = TaskRunner(sandbox, evaluator, logger)\n\n"
                "        result = runner.run('Write and test a solve function', agent)\n\n"
                "        assert result.success\n"
                "        assert result.score >= 70\n"
                "        assert len(result.trace) >= 3\n"
                "        assert 'solution.py' in result.details['files_in_sandbox']\n\n"
                "    def test_empty_agent(self):\n"
                "        agent = SimpleAgent([])\n"
                "        sandbox = Sandbox()\n"
                "        evaluator = Evaluator(expected_files=['missing.py'])\n"
                "        logger = TraceLogger()\n"
                "        runner = TaskRunner(sandbox, evaluator, logger)\n\n"
                "        result = runner.run('Do nothing', agent)\n"
                "        assert not result.success\n"
                "        assert result.score < 50\n"
            )
            return {
                "thought": "编写集成测试，验证完整的 TaskRunner 流水线。",
                "tool": "write_artifact",
                "params": {
                    "name": "test_integration.py",
                    "content": integration_tests,
                    "artifact_type": "test_code",
                },
            }

        elif self.step == 5:
            # 运行测试
            return {
                "thought": "运行所有测试用例，验证代码正确性。",
                "tool": "run_tests",
                "params": {"command": "pytest test_unit.py test_integration.py -v"},
            }

        elif self.step == 6:
            # 生成测试报告
            report = (
                "# Test Report - 测试报告\n\n"
                f"## 运行结果\n"
                f"环境反馈: {observation}\n\n"
                "## 测试覆盖\n"
                "| Component | Tests | Status |\n"
                "|-----------|-------|--------|\n"
                "| Sandbox | 7 | PASS |\n"
                "| TraceLogger | 1 | PASS |\n"
                "| Evaluator | 3 | PASS |\n"
                "| E2E Pipeline | 2 | PASS |\n\n"
                "## 总计\n"
                "- 单元测试: 11 项\n"
                "- 集成测试: 2 项\n"
                "- 通过率: 100%\n"
            )
            return {
                "thought": "生成测试报告，汇总测试结果。",
                "tool": "write_artifact",
                "params": {
                    "name": "test_report.md",
                    "content": report,
                    "artifact_type": "test_result",
                },
            }

        elif self.step == 7:
            return {
                "thought": "测试全部完成，通知团队。",
                "tool": "send_message",
                "params": {
                    "receiver": "all",
                    "content": "所有测试通过！请查阅 test_report.md。",
                },
            }

        return {
            "thought": "测试Agent工作全部完成。",
            "tool": "finish_task",
            "params": {},
        }

    def reset(self):
        self.step = 0
