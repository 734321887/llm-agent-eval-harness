# API Reference

## Base Classes (`harness_project.base`)

### `TraceEntry`
Dataclass recording a single evaluation step.

| Field | Type | Description |
|-------|------|-------------|
| `step` | `int` | Step number (1-indexed) |
| `observation` | `str` | Agent's observation before acting |
| `action` | `Dict[str, Any]` | Agent's action payload |
| `timestamp` | `str` | ISO format timestamp (auto-generated) |

### `EvaluationResult`
Dataclass for evaluation outcomes.

| Field | Type | Description |
|-------|------|-------------|
| `success` | `bool` | Whether the task succeeded |
| `score` | `float` | Numeric score |
| `trace` | `List[TraceEntry]` | Full execution trace |
| `metadata` | `Dict[str, Any]` | Additional info (final_state, elapsed_seconds, etc.) |

### `BaseAgent(ABC)`
| Method | Signature | Description |
|--------|-----------|-------------|
| `act` | `(observation: str, task: str) -> Dict[str, Any]` | Return `{"thought", "tool", "params"}` |
| `reset` | `() -> None` | Reset agent state |

### `BaseEnvironment(ABC)`
| Method | Signature | Description |
|--------|-----------|-------------|
| `execute` | `(tool_name: str, params: Dict) -> str` | Execute action, return observation |
| `get_state` | `() -> Dict[str, Any]` | Return current state |
| `reset` | `() -> None` | Reset to initial state |

### `BaseValidator(ABC)`
| Method | Signature | Description |
|--------|-----------|-------------|
| `validate` | `(state: Dict) -> Dict[str, Any]` | Return `{"success", "score", "details"}` |

---

## Harness (`harness_project.harness`)

### `AgentEvaluationHarness`

```python
AgentEvaluationHarness(
    agent: Union[BaseAgent, List[BaseAgent]],
    environment: BaseEnvironment,
    max_steps: int = 10,
    timeout: Optional[float] = None,
)
```

| Parameter | Description |
|-----------|-------------|
| `agent` | Single agent or list of agents for multi-phase evaluation |
| `environment` | The sandbox environment |
| `max_steps` | Max steps per agent phase |
| `timeout` | Total timeout in seconds (None = no limit) |

**Methods:**

#### `evaluate(task_instruction, validator) -> EvaluationResult`
Runs the full evaluation loop and returns structured results.

---

## Agents (`harness_project.agents`)

### `MockWebAgent()`
3-step web agent: navigate → click → finish.

### `CodeAgent(filename="app.py", content="print('hello world')")`
Writes a file then finishes.

### `ReviewAgent(filename="app.py")`
Runs a test on a file then finishes.

---

## Environments (`harness_project.environments`)

### `MockWebEnvironment()`
Simulated browser with pages, navigation, and click handling.

**Supported tools:** `navigate`, `click`

**State:** `current_url`, `purchased_tickets`, `wallet_balance`

### `CodeEnvironment()`
Simulated file system for code tasks.

**Supported tools:** `write_file`, `read_file`, `run_test`

**State:** `files` (dict), `total_operations` (int)

### `MultiAgentEnvironment(inner_env: BaseEnvironment)`
Wrapper that tracks which agent performed each action.

**Extra method:** `set_current_agent(name: str)`

---

## Validators (`harness_project.validators`)

### `WebValidator(expected_tickets=1, expected_balance=700)`
Checks ticket count and wallet balance.

### `CodeValidator(expected_file="app.py", expected_content="hello")`
Checks if file exists and contains expected content. Scores: 100 (pass), 50 (file exists, wrong content), 0 (file missing).

### `CompositeValidator(validators: List[BaseValidator])`
Combines multiple validators. All must pass for success. Score = average of all scores.
