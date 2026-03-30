# LLM Agent Evaluation Harness

A Python framework for evaluating AI agents in controlled sandbox environments. Inspired by research frameworks like WebArena, AgentBench, and SWE-bench.

## What It Does

This harness provides a standardized way to:
- **Test AI agents** in simulated environments (web browsers, file systems, etc.)
- **Trace execution** with step-by-step logging of observations, thoughts, and actions
- **Validate outcomes** using configurable validators with quantified scoring
- **Support multi-agent** scenarios where agents collaborate in sequential phases

## Architecture

```
┌─────────────────────────────────────────────┐
│            AgentEvaluationHarness            │
│                (Controller)                  │
│                                              │
│  ┌─────────┐    evaluate()    ┌───────────┐  │
│  │  Agent   │◄───────────────►│Environment│  │
│  │          │  observation     │           │  │
│  │ act() ───┼──action──────►  │ execute() │  │
│  └─────────┘                  └───────────┘  │
│       │                            │         │
│       └──────────┬─────────────────┘         │
│                  ▼                            │
│          ┌─────────────┐                     │
│          │  Validator   │                    │
│          │ validate()   │                    │
│          └─────────────┘                     │
└─────────────────────────────────────────────┘
```

## Quick Start

```python
from harness_project.harness import AgentEvaluationHarness
from harness_project.agents.web_agent import MockWebAgent
from harness_project.environments.web_env import MockWebEnvironment
from harness_project.validators.web_validator import WebValidator

# Create components
agent = MockWebAgent()
env = MockWebEnvironment()
validator = WebValidator(expected_tickets=1, expected_balance=700)

# Run evaluation
harness = AgentEvaluationHarness(agent, env, max_steps=10)
result = harness.evaluate("Buy a flight ticket.", validator)

print(f"Success: {result.success}, Score: {result.score}")
```

## Multi-Agent Example

```python
from harness_project.agents.code_agent import CodeAgent
from harness_project.agents.review_agent import ReviewAgent
from harness_project.environments.code_env import CodeEnvironment
from harness_project.validators.code_validator import CodeValidator

coder = CodeAgent(filename="app.py", content="print('hello world')")
reviewer = ReviewAgent(filename="app.py")
env = CodeEnvironment()
validator = CodeValidator(expected_file="app.py", expected_content="hello")

harness = AgentEvaluationHarness([coder, reviewer], env, max_steps=5)
result = harness.evaluate("Write and test hello world.", validator)
```

## Running Tests

```bash
cd harness_project/tests
python run_tests.py
# or
pytest harness_project/tests/ -v
```

## Extending the Framework

### Custom Agent
```python
from harness_project.base import BaseAgent

class MyAgent(BaseAgent):
    def act(self, observation: str, task: str) -> dict:
        # Your logic here
        return {"thought": "...", "tool": "...", "params": {...}}

    def reset(self):
        pass
```

### Custom Environment
```python
from harness_project.base import BaseEnvironment

class MyEnvironment(BaseEnvironment):
    def execute(self, tool_name: str, params: dict) -> str:
        # Handle tool execution
        return "observation string"

    def get_state(self) -> dict:
        return {"key": "value"}

    def reset(self):
        pass
```

### Custom Validator
```python
from harness_project.base import BaseValidator

class MyValidator(BaseValidator):
    def validate(self, state: dict) -> dict:
        return {"success": True, "score": 100.0, "details": "All good"}
```

## Project Structure

```
harness_project/
├── __init__.py           # Package exports
├── base.py               # Abstract base classes & data structures
├── harness.py            # Core evaluation engine
├── main.py               # Demo script
├── agents/
│   ├── web_agent.py      # Browser interaction agent
│   ├── code_agent.py     # Code writing agent
│   └── review_agent.py   # Code review agent
├── environments/
│   ├── web_env.py        # Simulated browser
│   ├── code_env.py       # Simulated file system
│   └── multi_agent_env.py# Multi-agent wrapper
├── validators/
│   ├── web_validator.py  # Web task validation
│   ├── code_validator.py # Code task validation
│   └── composite_validator.py  # Combines validators
├── tests/                # Comprehensive test suite
└── docs/                 # Documentation
```
