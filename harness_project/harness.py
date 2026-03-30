"""Core evaluation harness engine."""

import logging
import time
from typing import Any, Callable, Dict, List, Optional, Union

from .base import (
    BaseAgent,
    BaseEnvironment,
    BaseValidator,
    EvaluationResult,
    TraceEntry,
)


class AgentEvaluationHarness:
    """
    Main Evaluation Harness Engine.
    Runs an agent against a specific environment and tracks all actions
    for deep-trace debugging.

    Supports both:
    - Single agent evaluation
    - Multi-agent sequential evaluation (multiple agents in phases)
    """

    def __init__(
        self,
        agent: Union[BaseAgent, List[BaseAgent]],
        environment: BaseEnvironment,
        max_steps: int = 10,
        timeout: Optional[float] = None,
    ):
        self.agents = agent if isinstance(agent, list) else [agent]
        self.env = environment
        self.max_steps = max_steps
        self.timeout = timeout
        self.trace_logs: List[TraceEntry] = []

    def evaluate(
        self,
        task_instruction: str,
        validator: Union[BaseValidator, Callable],
    ) -> EvaluationResult:
        """
        Runs the evaluation loop for a given task.

        Args:
            task_instruction: The task description for the agent.
            validator: A BaseValidator instance, or a legacy callable(state) -> (success, score).

        Returns:
            EvaluationResult with success, score, trace, and metadata.
        """
        logging.info("--- STARTING HARNESS EVALUATION ---")
        logging.info(f"TASK: {task_instruction}")
        logging.info(f"Agents: {len(self.agents)}, Max steps: {self.max_steps}")

        self.trace_logs.clear()
        start_time = time.time()

        for agent_idx, agent in enumerate(self.agents):
            observation = "System booted. Waiting for commands."
            agent_name = type(agent).__name__

            logging.info(f"\n[Phase {agent_idx + 1}: {agent_name}]")

            for step in range(self.max_steps):
                # Timeout check
                if self.timeout and (time.time() - start_time) > self.timeout:
                    logging.warning("Evaluation timed out.")
                    break

                logging.info(f"--- Step {step + 1} ({agent_name}) ---")

                action_payload = agent.act(observation, task_instruction)
                tool = action_payload.get("tool")
                params = action_payload.get("params", {})

                logging.info(f"Agent Thought: {action_payload.get('thought')}")
                logging.info(f"Agent Action: {tool}({params})")

                entry = TraceEntry(
                    step=len(self.trace_logs) + 1,
                    observation=observation,
                    action=action_payload,
                )
                self.trace_logs.append(entry)

                if tool == "finish_task":
                    logging.info(f"{agent_name} declared task finished.")
                    break

                observation = self.env.execute(tool, params)
                logging.info(f"Environment Output: {observation}")

        return self._finalize(validator, start_time)

    def _finalize(
        self,
        validator: Union[BaseValidator, Callable],
        start_time: float,
    ) -> EvaluationResult:
        logging.info("--- EVALUATION COMPLETE ---")
        state = self.env.get_state()
        elapsed = time.time() - start_time

        # Support both BaseValidator and legacy callable
        if isinstance(validator, BaseValidator):
            result = validator.validate(state)
            success = result["success"]
            score = result["score"]
            details = result.get("details", "")
        else:
            success, score = validator(state)
            details = ""

        eval_result = EvaluationResult(
            success=success,
            score=score,
            trace=list(self.trace_logs),
            metadata={
                "final_state": state,
                "trace_length": len(self.trace_logs),
                "elapsed_seconds": round(elapsed, 3),
                "details": details,
            },
        )

        logging.info(f"Result: success={success}, score={score}, steps={len(self.trace_logs)}")
        return eval_result
