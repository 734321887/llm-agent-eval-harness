# Architecture Document

## Overview

The harness follows a **Controller-Agent-Environment** pattern, where the Harness orchestrates the interaction loop between Agents and Environments, then validates outcomes.

## Core Components

### 1. BaseAgent (`base.py`)

Abstract interface for all agents. An agent observes and acts.

**Contract:**
- `act(observation: str, task: str) -> dict` — Returns `{"thought", "tool", "params"}`
- `reset()` — Resets internal state for a new evaluation run
- Special tool `"finish_task"` signals completion

### 2. BaseEnvironment (`base.py`)

Abstract interface for all environments. An environment executes actions and maintains state.

**Contract:**
- `execute(tool_name: str, params: dict) -> str` — Executes a tool, returns observation
- `get_state() -> dict` — Returns the current state snapshot
- `reset()` — Resets to initial state

### 3. BaseValidator (`base.py`)

Abstract interface for outcome validation.

**Contract:**
- `validate(state: dict) -> dict` — Returns `{"success": bool, "score": float, "details": str}`

### 4. AgentEvaluationHarness (`harness.py`)

The orchestrator that runs the evaluation loop.

**Features:**
- Single-agent and multi-agent support (sequential phases)
- Configurable `max_steps` and `timeout`
- Structured trace logging via `TraceEntry` dataclass
- Returns `EvaluationResult` with full metadata
- Backward-compatible with legacy `callable(state) -> (bool, float)` validators

## Execution Flow

```
1. Harness.evaluate(task, validator) is called
2. For each agent in the agent list:
   a. Initial observation = "System booted. Waiting for commands."
   b. Loop up to max_steps:
      i.   Agent.act(observation, task) → action_payload
      ii.  Log TraceEntry(step, observation, action)
      iii. If action.tool == "finish_task" → break
      iv.  Environment.execute(tool, params) → new observation
      v.   Check timeout
3. Harness._finalize(validator):
   a. Get final state from environment
   b. Run validator on state
   c. Build and return EvaluationResult
```

## Data Structures

### TraceEntry
```python
@dataclass
class TraceEntry:
    step: int          # Global step number
    observation: str   # What the agent observed
    action: dict       # What the agent decided to do
    timestamp: str     # ISO format timestamp
```

### EvaluationResult
```python
@dataclass
class EvaluationResult:
    success: bool              # Did the task succeed?
    score: float               # Numeric score (0-100)
    trace: List[TraceEntry]    # Full execution trace
    metadata: dict             # final_state, elapsed_seconds, etc.
```

## Multi-Agent Execution

When multiple agents are provided as a list, they execute **sequentially in phases**:

```
Phase 1: CoderAgent
  Step 1: write_file → "Success: app.py saved"
  Step 2: finish_task → done

Phase 2: ReviewerAgent
  Step 3: run_test → "Test Passed"
  Step 4: finish_task → done

Finalize: Validator checks state → EvaluationResult
```

Each agent gets a fresh initial observation at the start of its phase, but operates on the same shared environment state.

## Extension Points

| What to extend | How |
|---|---|
| New agent type | Subclass `BaseAgent`, implement `act()` and `reset()` |
| New environment | Subclass `BaseEnvironment`, implement `execute()`, `get_state()`, `reset()` |
| New validator | Subclass `BaseValidator`, implement `validate()` |
| Combine validators | Use `CompositeValidator([v1, v2, ...])` |
| Wrap environment | Use `MultiAgentEnvironment(inner_env)` to track per-agent actions |
