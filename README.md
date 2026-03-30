# LLM Agent Evaluation Harness

A multi-agent evaluation framework for testing and benchmarking LLM-based autonomous agents in sandbox environments.

Inspired by leading research: [AgentBench](https://arxiv.org/abs/2308.03688), [WebArena](https://arxiv.org/abs/2307.13854), [SWE-bench](https://arxiv.org/abs/2310.06770), and [EleutherAI's lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness).

## Key Features

- **Sandbox Environments** - Isolated execution environments (simulated browser, file system) for safe agent evaluation
- **Deep-Trace Debugging** - Complete step-by-step execution trace with thought/action/result recording
- **Multi-Agent Collaboration** - Pipeline orchestrator for agents with different roles (Architect, Doc Writer, Test Writer)
- **Multi-Dimensional Scoring** - Configurable validators that score agent performance across multiple dimensions
- **Shared Workspace** - Artifact management system for inter-agent communication and collaboration
- **50 Automated Tests** - Comprehensive test suite covering all components

## Architecture

```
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
```

## Project Structure

```
├── run_all.py                          # One-click entry point (4 scenarios + tests)
├── harness_project/                    # Main framework package
│   ├── base.py                         # Abstract base classes
│   ├── harness.py                      # Core evaluation engine
│   ├── agents/                         # Agent implementations
│   │   ├── web_agent.py                # Browser interaction agent
│   │   ├── code_agent.py               # Code writing agent
│   │   └── review_agent.py             # Code review agent
│   ├── environments/                   # Sandbox environments
│   │   ├── web_env.py                  # Simulated browser (WebArena-style)
│   │   ├── code_env.py                 # Simulated file system
│   │   └── multi_agent_env.py          # Multi-agent environment wrapper
│   ├── validators/                     # Evaluation validators
│   │   ├── web_validator.py            # Web task validation
│   │   ├── code_validator.py           # Code task validation
│   │   └── composite_validator.py      # Composite validator
│   ├── collaboration/                  # Multi-agent collaboration module
│   │   ├── workspace.py                # Shared workspace + artifact system
│   │   ├── agents.py                   # Specialized agents (Architect/Doc/Test)
│   │   ├── environment.py              # Collaboration environment
│   │   ├── orchestrator.py             # Pipeline orchestrator with deep-trace
│   │   └── validator.py                # Multi-dimensional scoring
│   └── tests/                          # Test suite (50 tests)
│       ├── test_agent.py               # Agent tests
│       ├── test_environment.py         # Environment tests
│       ├── test_harness.py             # Engine tests
│       ├── test_integration.py         # Integration tests
│       └── test_multi_agent.py         # Multi-agent tests
└── output/                             # Generated artifacts from agent runs
```

## Quick Start

### Prerequisites

- Python 3.10+
- pytest (for running tests)

### Install

```bash
git clone https://github.com/YOUR_USERNAME/llm-agent-eval-harness.git
cd llm-agent-eval-harness
pip install pytest
```

### Run All Scenarios

```bash
python run_all.py
```

### Run Individual Scenarios

```bash
python run_all.py --web      # Web agent flight booking
python run_all.py --code     # Dual agent code write + review
python run_all.py --collab   # Multi-agent collaboration pipeline
python run_all.py --test     # Run test suite only
```

## Evaluation Scenarios

### Scenario 1: Web Agent (Browser Interaction)

A simulated browser environment where an agent navigates to a flight booking site and purchases a ticket. Validates correct URL navigation, button clicks, and state changes.

### Scenario 2: Dual Agent (Code + Review)

Two agents work sequentially: a **CodeAgent** writes a Python file, then a **ReviewAgent** runs tests to verify correctness. Demonstrates multi-phase agent evaluation.

### Scenario 3: Multi-Agent Collaboration Pipeline

Three specialized agents collaborate through a shared workspace:

| Agent | Role | Outputs |
|-------|------|---------|
| **ArchitectAgent** | System design, core code | project_plan.md, architecture.md, harness_core.py |
| **DocAgent** | Documentation | api_reference.md, quickstart_guide.md |
| **TestAgent** | Testing & verification | test_unit.py, test_integration.py, test_report.md |

The orchestrator schedules agents in phases, records a complete execution trace (19 steps), and the validator scores results across 5 dimensions:

- Required artifacts (30%)
- Type coverage (25%)
- Artifact count (15%)
- Inter-agent collaboration (15%)
- Multi-author diversity (15%)

## Extending the Framework

### Define a Custom Agent

```python
from harness_project.base import BaseAgent

class MyAgent(BaseAgent):
    def act(self, observation: str, task: str) -> dict:
        return {
            "thought": "I will solve the task",
            "tool": "write_file",
            "params": {"filename": "solution.py", "content": "..."}
        }

    def reset(self):
        pass
```

### Define a Custom Environment

```python
from harness_project.base import BaseEnvironment

class MyEnvironment(BaseEnvironment):
    def execute(self, tool_name: str, params: dict) -> str:
        # Handle tool execution
        return "result"

    def get_state(self) -> dict:
        return {"key": "value"}

    def reset(self):
        pass
```

### Define a Custom Validator

```python
from harness_project.base import BaseValidator

class MyValidator(BaseValidator):
    def validate(self, state: dict) -> dict:
        return {
            "success": True,
            "score": 95.0,
            "details": "All checks passed"
        }
```

### Run Evaluation

```python
from harness_project.harness import AgentEvaluationHarness

harness = AgentEvaluationHarness(agent, environment, max_steps=20)
result = harness.evaluate("Task description", validator)
print(f"Score: {result.score}, Success: {result.success}")
```

## Research Context

This project implements concepts from recent AI agent evaluation research:

| Feature | Research Reference |
|---------|-------------------|
| Sandbox environments | SWE-bench (Princeton, 2024), WebArena (CMU, 2023) |
| Multi-environment benchmarking | AgentBench (Tsinghua, 2023) |
| Standardized evaluation | EleutherAI Language Model Evaluation Harness |
| Deep-trace replay debugging | Enterprise Agent Reliability frameworks |
| Multi-agent collaboration | Multi-Agent Systems research |

## Test Results

```
50 passed in 0.24s

Scenario Results:
  web:           PASS (100/100)
  code:          PASS (100/100)
  collaboration: PASS (Orchestrator 80/100, Validator 100/100)
  tests:         PASS (50/50)
```

## License

MIT
