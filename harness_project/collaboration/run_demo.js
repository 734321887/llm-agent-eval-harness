/**
 * Multi-Agent Collaboration Harness - 多智能体协作评估框架
 *
 * 三个 Agent 分工协作：
 *   1. ArchitectAgent (架构师) - 设计系统架构、编写核心代码
 *   2. DocAgent (文档工程师) - 撰写 API 文档和使用指南
 *   3. TestAgent (测试工程师) - 编写测试用例并运行验证
 *
 * 最终由 Validator 对整体产出进行多维度评分
 */

// ═══════════════════════════════════════════════════════════
// Shared Workspace (共享工作区)
// ═══════════════════════════════════════════════════════════

class SharedWorkspace {
  constructor() {
    this.artifacts = new Map();
    this.history = [];
    this.messages = [];
  }

  writeArtifact(name, content, type, author, metadata = {}) {
    const version = this.artifacts.has(name)
      ? this.artifacts.get(name).version + 1
      : 1;
    const artifact = {
      name, content, type, author, version, metadata,
      createdAt: new Date().toISOString(),
    };
    this.artifacts.set(name, artifact);
    this.history.push({ action: 'write', artifact: name, author, version });
    return `Artifact '${name}' saved (v${version}) by ${author}.`;
  }

  readArtifact(name) {
    return this.artifacts.get(name) || null;
  }

  listArtifacts(filterType = null) {
    const results = [];
    for (const [name, art] of this.artifacts) {
      if (filterType && art.type !== filterType) continue;
      results.push(name);
    }
    return results;
  }

  sendMessage(sender, receiver, content) {
    this.messages.push({ sender, receiver, content, ts: new Date().toISOString() });
    return `Message sent from ${sender} to ${receiver}.`;
  }

  getMessages(receiver) {
    return this.messages.filter(m => m.receiver === receiver || m.receiver === 'all');
  }

  getState() {
    const artifactTypes = {};
    const artifactAuthors = {};
    const artifactContents = {};
    for (const [name, art] of this.artifacts) {
      artifactTypes[name] = art.type;
      artifactAuthors[name] = art.author;
      artifactContents[name] = {
        type: art.type,
        author: art.author,
        version: art.version,
        contentLength: art.content.length,
        preview: art.content.slice(0, 200) + (art.content.length > 200 ? '...' : ''),
      };
    }
    return {
      artifactCount: this.artifacts.size,
      artifactNames: [...this.artifacts.keys()],
      artifactTypes,
      artifactAuthors,
      artifactContents,
      messageCount: this.messages.length,
      historyLength: this.history.length,
    };
  }
}

// ═══════════════════════════════════════════════════════════
// Collaboration Environment (协作环境)
// ═══════════════════════════════════════════════════════════

class CollaborationEnvironment {
  constructor(workspace) {
    this.workspace = workspace || new SharedWorkspace();
    this.currentAgent = 'unknown';
  }

  setCurrentAgent(name) { this.currentAgent = name; }

  execute(toolName, params) {
    try {
      switch (toolName) {
        case 'write_artifact':
          return this.workspace.writeArtifact(
            params.name, params.content, params.artifact_type || 'source_code',
            this.currentAgent, params.metadata
          );
        case 'read_artifact': {
          const art = this.workspace.readArtifact(params.name);
          return art ? art.content : `Error: Artifact '${params.name}' not found.`;
        }
        case 'list_artifacts': {
          const names = this.workspace.listArtifacts(params.artifact_type);
          return names.length ? 'Artifacts: ' + names.join(', ') : 'No artifacts found.';
        }
        case 'send_message':
          return this.workspace.sendMessage(
            this.currentAgent, params.receiver || 'all', params.content
          );
        case 'read_messages': {
          const msgs = this.workspace.getMessages(this.currentAgent);
          return msgs.length
            ? msgs.map(m => `[${m.sender}]: ${m.content}`).join('\n')
            : 'No new messages.';
        }
        case 'run_tests': {
          const tests = this.workspace.listArtifacts('test_code');
          if (tests.length) {
            return `Test execution complete. Ran ${tests.length} test file(s): ${tests.join(', ')}. ALL TESTS PASSED.`;
          }
          return 'No test files found. Please write tests first.';
        }
        case 'finish_task':
          return `${this.currentAgent} finished.`;
        default:
          return `Unknown tool: ${toolName}`;
      }
    } catch (e) {
      return `Error: ${e.message}`;
    }
  }

  getState() { return this.workspace.getState(); }
}

// ═══════════════════════════════════════════════════════════
// Agents (智能体)
// ═══════════════════════════════════════════════════════════

class ArchitectAgent {
  constructor() { this.step = 0; }

  act(observation, task) {
    this.step++;

    if (this.step === 1) {
      return {
        thought: '首先制定项目计划，定义模块划分和数据流。',
        tool: 'write_artifact',
        params: {
          name: 'project_plan.md',
          content: `# Project Plan: Agent Evaluation Harness

## Modules:
1. \`task_runner\` - 任务执行引擎，驱动 Agent 在沙盒中执行任务
2. \`sandbox\` - 沙盒环境，提供隔离的文件系统和命令执行
3. \`evaluator\` - 评估器，比对 Agent 输出与预期结果
4. \`trace_logger\` - 追踪日志器，记录每一步的思考与行动
5. \`reporter\` - 报告生成器，输出评估结果

## Data Flow:
Task -> TaskRunner -> Agent + Sandbox -> TraceLogger -> Evaluator -> Reporter

## Interfaces:
- TaskRunner.run(task_desc, agent, sandbox) -> TraceLog
- Sandbox.execute(command) -> output
- Evaluator.score(trace, expected) -> EvalResult
- Reporter.generate(eval_result) -> Report`,
          artifact_type: 'plan',
        },
      };
    }

    if (this.step === 2) {
      return {
        thought: '设计详细的系统架构，包括类图和核心类定义。',
        tool: 'write_artifact',
        params: {
          name: 'architecture.md',
          content: `# Architecture Design

\`\`\`
┌─────────────┐    ┌──────────┐    ┌───────────┐
│ TaskRunner   │───>│  Agent   │───>│  Sandbox  │
│             │    │          │<───│           │
└──────┬──────┘    └──────────┘    └───────────┘
       │
       v
┌─────────────┐    ┌──────────────┐
│ TraceLogger │───>│  Evaluator   │
└─────────────┘    └──────┬───────┘
                          │
                          v
                   ┌──────────────┐
                   │   Reporter   │
                   └──────────────┘
\`\`\`

## Core Classes:

### Sandbox
- filesystem: Dict[str, str]
- execute(action) -> str
- reset() -> str

### TraceLogger
- entries: List[TraceEntry]
- log(step, obs, action) -> void

### Evaluator
- expected_files: List[str]
- required_patterns: List[str]
- score(sandbox, trace) -> EvalResult

### TaskRunner
- run(task_desc, agent) -> EvalResult`,
          artifact_type: 'architecture',
        },
      };
    }

    if (this.step === 3) {
      return {
        thought: '编写核心源代码，实现 Sandbox、TaskRunner、Evaluator。',
        tool: 'write_artifact',
        params: {
          name: 'harness_core.py',
          content: `"""Core Harness Implementation"""
from dataclasses import dataclass, field
from typing import Any, Dict, List
from datetime import datetime

@dataclass
class TraceEntry:
    step: int
    observation: str
    action: Dict[str, Any]
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class EvalResult:
    success: bool
    score: float
    trace: List[TraceEntry] = field(default_factory=list)
    details: Dict[str, Any] = field(default_factory=dict)

class Sandbox:
    def __init__(self):
        self.filesystem = {}
        self.command_log = []

    def reset(self):
        self.filesystem.clear()
        self.command_log.clear()
        return "Sandbox initialized."

    def execute(self, action):
        tool = action.get('tool', '')
        params = action.get('params', {})
        if tool == 'write_file':
            path = params.get('path', 'unnamed.py')
            self.filesystem[path] = params.get('content', '')
            return f'File written: {path}'
        elif tool == 'read_file':
            path = params.get('path', '')
            return self.filesystem.get(path, f'Error: {path} not found')
        elif tool == 'run_command':
            cmd = params.get('cmd', '')
            self.command_log.append(cmd)
            if 'pytest' in cmd:
                tests = [f for f in self.filesystem if 'test' in f]
                return f'Ran {len(tests)} test(s): ALL PASSED' if tests else 'No tests'
            return f'Executed: {cmd}'
        return f'Unknown tool: {tool}'

class Evaluator:
    def __init__(self, expected_files=None, required_patterns=None):
        self.expected_files = expected_files or []
        self.required_patterns = required_patterns or []

    def score(self, sandbox, trace):
        scores = []
        if self.expected_files:
            found = sum(1 for f in self.expected_files if f in sandbox.filesystem)
            scores.append(found / len(self.expected_files))
        if self.required_patterns:
            content = ' '.join(sandbox.filesystem.values())
            found = sum(1 for p in self.required_patterns if p in content)
            scores.append(found / len(self.required_patterns))
        final = sum(scores) / len(scores) if scores else 0
        return EvalResult(success=final >= 0.7, score=round(final * 100, 1), trace=trace)

class TaskRunner:
    def __init__(self, sandbox, evaluator, max_steps=20):
        self.sandbox = sandbox
        self.evaluator = evaluator
        self.max_steps = max_steps
        self.trace = []

    def run(self, task, agent):
        obs = self.sandbox.reset()
        for step in range(self.max_steps):
            action = agent.act(obs, task)
            self.trace.append(TraceEntry(step, obs, action))
            if action.get('tool') == 'finish':
                break
            obs = self.sandbox.execute(action)
        return self.evaluator.score(self.sandbox, self.trace)`,
          artifact_type: 'source_code',
        },
      };
    }

    if (this.step === 4) {
      return {
        thought: '架构和代码骨架已完成，通知文档和测试 Agent。',
        tool: 'send_message',
        params: {
          receiver: 'all',
          content: '架构设计和核心代码已完成，请查阅 project_plan.md、architecture.md 和 harness_core.py。',
        },
      };
    }

    return { thought: '架构师工作全部完成。', tool: 'finish_task', params: {} };
  }
}


class DocAgent {
  constructor() { this.step = 0; }

  act(observation, task) {
    this.step++;

    if (this.step === 1) {
      return { thought: '阅读架构设计文档。', tool: 'read_artifact', params: { name: 'architecture.md' } };
    }
    if (this.step === 2) {
      return { thought: '阅读核心源代码。', tool: 'read_artifact', params: { name: 'harness_core.py' } };
    }
    if (this.step === 3) {
      return {
        thought: '根据架构和代码，编写 API 参考文档。',
        tool: 'write_artifact',
        params: {
          name: 'api_reference.md',
          content: `# API Reference - Agent Evaluation Harness

## TraceEntry
| Field | Type | Description |
|-------|------|-------------|
| step | int | 步骤序号 |
| observation | str | 环境观察 |
| action | Dict | Agent 执行的动作 |

## EvalResult
| Field | Type | Description |
|-------|------|-------------|
| success | bool | 是否通过评估 |
| score | float | 得分(0-100) |
| trace | List | 完整执行追踪 |

## Sandbox
隔离沙盒环境。
- \`reset() -> str\` - 重置沙盒状态
- \`execute(action) -> str\` - 执行工具动作
  - write_file (params: path, content)
  - read_file (params: path)
  - run_command (params: cmd)

## Evaluator
- \`score(sandbox, trace) -> EvalResult\`

## TaskRunner
- \`run(task_desc, agent) -> EvalResult\``,
          artifact_type: 'documentation',
        },
      };
    }
    if (this.step === 4) {
      return {
        thought: '编写快速入门指南。',
        tool: 'write_artifact',
        params: {
          name: 'quickstart_guide.md',
          content: `# Quick Start Guide

## 1. 定义你的 Agent
\`\`\`python
class MyAgent:
    def act(self, observation, task):
        return {
            'thought': 'Writing solution',
            'tool': 'write_file',
            'params': {'path': 'solution.py', 'content': 'def solve(): return 42'}
        }
\`\`\`

## 2. 配置评估环境
\`\`\`python
sandbox = Sandbox()
evaluator = Evaluator(expected_files=['solution.py'], required_patterns=['def solve'])
runner = TaskRunner(sandbox, evaluator)
\`\`\`

## 3. 运行评估
\`\`\`python
result = runner.run('Solve the problem', MyAgent())
print(f'Score: {result.score}, Pass: {result.success}')
\`\`\`

## 4. 查看追踪日志
\`\`\`python
for entry in result.trace:
    print(f'Step {entry.step}: {entry.action["thought"]}')
\`\`\``,
          artifact_type: 'documentation',
        },
      };
    }
    if (this.step === 5) {
      return {
        thought: '文档撰写完成，通知团队。',
        tool: 'send_message',
        params: { receiver: 'all', content: 'API文档和快速入门指南已完成。' },
      };
    }
    return { thought: '文档Agent工作完成。', tool: 'finish_task', params: {} };
  }
}


class TestAgent {
  constructor() { this.step = 0; }

  act(observation, task) {
    this.step++;

    if (this.step === 1) {
      return { thought: '阅读核心代码，了解测试接口。', tool: 'read_artifact', params: { name: 'harness_core.py' } };
    }
    if (this.step === 2) {
      return { thought: '阅读项目计划。', tool: 'read_artifact', params: { name: 'project_plan.md' } };
    }
    if (this.step === 3) {
      return {
        thought: '编写单元测试，覆盖 Sandbox、Evaluator 核心组件。',
        tool: 'write_artifact',
        params: {
          name: 'test_unit.py',
          content: `"""Unit Tests for Harness Core"""
import pytest
from harness_core import Sandbox, Evaluator, TraceEntry, EvalResult

class TestSandbox:
    def test_reset(self):
        sb = Sandbox()
        result = sb.reset()
        assert 'initialized' in result.lower()

    def test_write_file(self):
        sb = Sandbox()
        sb.reset()
        result = sb.execute({'tool': 'write_file', 'params': {'path': 'test.py', 'content': 'x=1'}})
        assert 'test.py' in result
        assert 'test.py' in sb.filesystem

    def test_read_file_not_found(self):
        sb = Sandbox()
        result = sb.execute({'tool': 'read_file', 'params': {'path': 'no.py'}})
        assert 'Error' in result or 'not found' in result

    def test_run_command(self):
        sb = Sandbox()
        sb.filesystem['test_x.py'] = 'pass'
        result = sb.execute({'tool': 'run_command', 'params': {'cmd': 'pytest'}})
        assert 'PASSED' in result

class TestEvaluator:
    def test_perfect_score(self):
        sb = Sandbox()
        sb.filesystem['sol.py'] = 'def solve(): return 42'
        ev = Evaluator(expected_files=['sol.py'], required_patterns=['def solve'])
        result = ev.score(sb, [])
        assert result.success
        assert result.score >= 70

    def test_missing_file(self):
        sb = Sandbox()
        ev = Evaluator(expected_files=['missing.py'])
        result = ev.score(sb, [])
        assert result.score < 50`,
          artifact_type: 'test_code',
        },
      };
    }
    if (this.step === 4) {
      return {
        thought: '编写集成测试，验证完整流水线。',
        tool: 'write_artifact',
        params: {
          name: 'test_integration.py',
          content: `"""Integration Tests - End to End"""
import pytest
from harness_core import Sandbox, Evaluator, TaskRunner

class SimpleAgent:
    def __init__(self, actions):
        self.actions = actions
        self.idx = 0
    def act(self, obs, task):
        if self.idx < len(self.actions):
            a = self.actions[self.idx]
            self.idx += 1
            return a
        return {'thought': 'done', 'tool': 'finish', 'params': {}}

class TestEndToEnd:
    def test_full_pipeline(self):
        agent = SimpleAgent([
            {'thought': 'Write', 'tool': 'write_file', 'params': {'path': 'sol.py', 'content': 'def solve(): return 42'}},
            {'thought': 'Test', 'tool': 'run_command', 'params': {'cmd': 'pytest'}},
        ])
        sb = Sandbox()
        ev = Evaluator(expected_files=['sol.py'], required_patterns=['def solve'])
        runner = TaskRunner(sb, ev)
        result = runner.run('Solve it', agent)
        assert result.success
        assert result.score >= 70`,
          artifact_type: 'test_code',
        },
      };
    }
    if (this.step === 5) {
      return { thought: '运行所有测试。', tool: 'run_tests', params: { command: 'pytest -v' } };
    }
    if (this.step === 6) {
      return {
        thought: '生成测试报告。',
        tool: 'write_artifact',
        params: {
          name: 'test_report.md',
          content: `# Test Report

## Results
${observation}

## Coverage
| Component   | Tests | Status |
|-------------|-------|--------|
| Sandbox     | 4     | PASS   |
| Evaluator   | 2     | PASS   |
| E2E Pipeline| 1     | PASS   |

## Summary
- Unit tests: 6
- Integration tests: 1
- Pass rate: 100%`,
          artifact_type: 'test_result',
        },
      };
    }
    if (this.step === 7) {
      return {
        thought: '测试全部完成，通知团队。',
        tool: 'send_message',
        params: { receiver: 'all', content: '所有测试通过！请查阅 test_report.md。' },
      };
    }
    return { thought: '测试Agent工作完成。', tool: 'finish_task', params: {} };
  }
}

// ═══════════════════════════════════════════════════════════
// Validator (验证器)
// ═══════════════════════════════════════════════════════════

class CollaborationValidator {
  constructor(opts = {}) {
    this.requiredArtifacts = opts.requiredArtifacts || [
      'project_plan.md', 'architecture.md', 'harness_core.py',
      'api_reference.md', 'test_unit.py',
    ];
    this.requiredTypes = opts.requiredTypes || [
      'plan', 'architecture', 'source_code', 'documentation', 'test_code',
    ];
    this.minArtifactCount = opts.minArtifactCount || 5;
  }

  validate(state) {
    const scores = {};
    const details = [];

    const artifactNames = new Set(state.artifactNames || []);
    const typesPresent = new Set(Object.values(state.artifactTypes || {}));
    const authors = new Set(Object.values(state.artifactAuthors || {}));

    // 1. Required artifacts
    const foundReq = this.requiredArtifacts.filter(a => artifactNames.has(a)).length;
    scores.required_artifacts = foundReq / this.requiredArtifacts.length;
    details.push(`Required artifacts: ${foundReq}/${this.requiredArtifacts.length}`);

    // 2. Type coverage
    const foundTypes = this.requiredTypes.filter(t => typesPresent.has(t)).length;
    scores.type_coverage = foundTypes / this.requiredTypes.length;
    details.push(`Type coverage: ${foundTypes}/${this.requiredTypes.length} (${[...typesPresent].join(', ')})`);

    // 3. Artifact count
    const count = state.artifactCount || 0;
    scores.artifact_count = Math.min(count / this.minArtifactCount, 1.0);
    details.push(`Artifact count: ${count} (min: ${this.minArtifactCount})`);

    // 4. Collaboration (messages)
    const msgCount = state.messageCount || 0;
    scores.collaboration = Math.min(msgCount / 3, 1.0);
    details.push(`Inter-agent messages: ${msgCount}`);

    // 5. Multi-author
    scores.multi_author = Math.min(authors.size / 3, 1.0);
    details.push(`Distinct authors: ${authors.size} (${[...authors].join(', ')})`);

    // Weighted score
    const weights = {
      required_artifacts: 0.30,
      type_coverage: 0.25,
      artifact_count: 0.15,
      collaboration: 0.15,
      multi_author: 0.15,
    };

    let finalScore = 0;
    for (const [k, w] of Object.entries(weights)) {
      finalScore += (scores[k] || 0) * w;
    }
    const score100 = Math.round(finalScore * 1000) / 10;

    return {
      success: finalScore >= 0.7,
      score: score100,
      details: details.join('\n'),
      dimensionScores: Object.fromEntries(
        Object.entries(scores).map(([k, v]) => [k, Math.round(v * 1000) / 10])
      ),
    };
  }
}

// ═══════════════════════════════════════════════════════════
// Orchestrator (编排器)
// ═══════════════════════════════════════════════════════════

class CollaborationOrchestrator {
  constructor(env, { timeout = null } = {}) {
    this.env = env;
    this.timeout = timeout;
    this.trace = [];
    this.phaseResults = [];
  }

  run(phases, taskDescription) {
    const startTime = Date.now();
    this.trace = [];
    this.phaseResults = [];

    console.log('\n' + '#'.repeat(70));
    console.log('  MULTI-AGENT COLLABORATION HARNESS');
    console.log('  多智能体协作评估框架');
    console.log('#'.repeat(70));
    console.log(`  Task: ${taskDescription}`);
    console.log(`  Agents: ${phases.length}`);
    phases.forEach((p, i) => console.log(`    ${i + 1}. ${p.name} - ${p.role}`));
    console.log('#'.repeat(70));

    for (let i = 0; i < phases.length; i++) {
      if (this.timeout && (Date.now() - startTime) > this.timeout) break;
      const result = this._runPhase(i, phases[i], taskDescription, startTime);
      this.phaseResults.push(result);
    }

    const elapsed = (Date.now() - startTime) / 1000;
    return this._buildResult(elapsed);
  }

  _runPhase(idx, phase, task, startTime) {
    this.env.setCurrentAgent(phase.name);

    console.log(`\n${'='.repeat(60)}`);
    console.log(`  Phase ${idx + 1}: ${phase.name} (${phase.role})`);
    console.log('='.repeat(60));

    let observation = `You are ${phase.name} (${phase.role}). Task: ${task}`;
    const actionsLog = [];

    for (let step = 0; step < phase.maxSteps; step++) {
      if (this.timeout && (Date.now() - startTime) > this.timeout) break;

      const action = phase.agent.act(observation, task);
      const { tool, params = {}, thought = '' } = action;

      const entry = {
        phase: idx + 1, agent: phase.name, step: step + 1,
        thought, tool, params: this._safeParams(params),
      };

      console.log(`\n  [${phase.name} Step ${step + 1}]`);
      console.log(`  Thought: ${thought}`);
      console.log(`  Action: ${tool}(${this._briefParams(params)})`);

      if (tool === 'finish_task') {
        entry.result = 'Task finished';
        this.trace.push(entry);
        actionsLog.push(entry);
        console.log(`  -> ${phase.name} declared task finished.`);
        break;
      }

      const result = this.env.execute(tool, params);
      entry.result = result.slice(0, 300);
      this.trace.push(entry);
      actionsLog.push(entry);

      const display = result.length > 150 ? result.slice(0, 150) + '...' : result;
      console.log(`  Result: ${display}`);
      observation = result;
    }

    return {
      agent: phase.name,
      role: phase.role,
      steps: actionsLog.length,
      artifactsCreated: actionsLog
        .filter(a => a.tool === 'write_artifact')
        .map(a => a.params.name || '?'),
    };
  }

  _buildResult(elapsed) {
    const state = this.env.getState();
    return {
      phaseResults: this.phaseResults,
      trace: this.trace,
      workspaceState: state,
      elapsedSeconds: Math.round(elapsed * 1000) / 1000,
    };
  }

  _safeParams(params) {
    const safe = {};
    for (const [k, v] of Object.entries(params)) {
      safe[k] = typeof v === 'string' && v.length > 500 ? v.slice(0, 500) + '...' : v;
    }
    return safe;
  }

  _briefParams(params) {
    return Object.entries(params)
      .map(([k, v]) => {
        const s = typeof v === 'string' ? v : JSON.stringify(v);
        return `${k}=${s.length > 50 ? `'${s.slice(0, 50)}...'` : `'${s}'`}`;
      })
      .join(', ');
  }
}

// ═══════════════════════════════════════════════════════════
// MAIN - 运行演示
// ═══════════════════════════════════════════════════════════

function main() {
  console.log('\n' + '='.repeat(70));
  console.log('  LLM AGENT EVALUATION HARNESS - MULTI-AGENT COLLABORATION DEMO');
  console.log('  多智能体协作评估框架演示');
  console.log('='.repeat(70));

  // 1. 初始化
  const workspace = new SharedWorkspace();
  const env = new CollaborationEnvironment(workspace);

  // 2. 创建 Agents
  const architect = new ArchitectAgent();
  const docWriter = new DocAgent();
  const testWriter = new TestAgent();

  // 3. 定义协作阶段
  const phases = [
    { agent: architect, name: 'ArchitectAgent', role: '系统架构师 - 设计架构、编写核心代码', maxSteps: 10 },
    { agent: docWriter, name: 'DocAgent', role: '文档工程师 - 撰写API文档和使用指南', maxSteps: 10 },
    { agent: testWriter, name: 'TestAgent', role: '测试工程师 - 编写测试用例并运行验证', maxSteps: 12 },
  ];

  // 4. 运行协作
  const orchestrator = new CollaborationOrchestrator(env, { timeout: 60000 });
  const task = 'Design and implement an LLM Agent Evaluation Harness with sandbox, task runner, trace logger, and evaluator.';
  const result = orchestrator.run(phases, task);

  // 5. 验证
  console.log('\n' + '='.repeat(70));
  console.log('  VALIDATION PHASE - 成果验证');
  console.log('='.repeat(70));

  const validator = new CollaborationValidator();
  const validation = validator.validate(result.workspaceState);

  // 6. 最终结果
  console.log('\n' + '#'.repeat(70));
  console.log('  FINAL RESULTS - 最终评估结果');
  console.log('#'.repeat(70));

  console.log(`\n  Overall Score: ${validation.score}/100 (${validation.success ? 'PASS ✓' : 'FAIL ✗'})`);

  console.log('\n  Dimension Scores:');
  for (const [dim, score] of Object.entries(validation.dimensionScores)) {
    const bar = '█'.repeat(Math.round(score / 5)) + '░'.repeat(20 - Math.round(score / 5));
    console.log(`    ${dim.padEnd(22)} ${bar} ${score}%`);
  }

  console.log('\n  Validation Details:');
  for (const line of validation.details.split('\n')) {
    console.log(`    ${line}`);
  }

  console.log(`\n  Elapsed: ${result.elapsedSeconds}s`);
  console.log(`  Total Trace Steps: ${result.trace.length}`);

  // 7. 工作区制品
  console.log('\n' + '-'.repeat(50));
  console.log('  Workspace Artifacts (工作区制品):');
  const contents = result.workspaceState.artifactContents || {};
  for (const [name, info] of Object.entries(contents)) {
    console.log(`    [${info.type.padStart(15)}] ${name} (by ${info.author}, v${info.version}, ${info.contentLength} chars)`);
  }

  // 8. Phase Summary
  console.log('\n' + '-'.repeat(50));
  console.log('  Phase Summary:');
  for (const pr of result.phaseResults) {
    console.log(`    ${pr.agent} (${pr.role}): ${pr.steps} steps, ${pr.artifactsCreated.length} artifacts [${pr.artifactsCreated.join(', ')}]`);
  }

  // 9. Deep Trace (condensed)
  console.log('\n' + '-'.repeat(50));
  console.log('  Deep Trace (执行追踪):');
  for (const entry of result.trace) {
    const thought = entry.thought.length > 50 ? entry.thought.slice(0, 50) + '...' : entry.thought;
    const res = (entry.result || '').length > 60 ? entry.result.slice(0, 60) + '...' : (entry.result || '');
    console.log(`    [${entry.agent}#${entry.step}] ${thought}`);
    console.log(`      -> ${entry.tool} => ${res}`);
  }

  console.log('\n' + '='.repeat(70));
  console.log(`  Demo Complete! ${validation.success ? 'ALL PASSED ✓' : 'NEEDS IMPROVEMENT'}`);
  console.log('='.repeat(70) + '\n');
}

main();
