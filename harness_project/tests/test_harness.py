"""Tests for the core AgentEvaluationHarness."""

import pytest
from harness_project.harness import AgentEvaluationHarness
from harness_project.agents.web_agent import MockWebAgent
from harness_project.environments.web_env import MockWebEnvironment
from harness_project.validators.web_validator import WebValidator
from harness_project.base import BaseAgent, EvaluationResult


class TestHarnessBasic:
    def test_evaluate_returns_result(self, web_harness, web_validator):
        result = web_harness.evaluate("buy ticket", web_validator)
        assert isinstance(result, EvaluationResult)

    def test_evaluate_success(self, web_harness, web_validator):
        result = web_harness.evaluate("buy ticket", web_validator)
        assert result.success is True
        assert result.score == 100.0

    def test_trace_logged(self, web_harness, web_validator):
        result = web_harness.evaluate("buy ticket", web_validator)
        assert len(result.trace) == 3  # navigate, click, finish

    def test_metadata_populated(self, web_harness, web_validator):
        result = web_harness.evaluate("buy ticket", web_validator)
        assert "final_state" in result.metadata
        assert "trace_length" in result.metadata
        assert "elapsed_seconds" in result.metadata

    def test_max_steps_respected(self):
        """Agent that never finishes should be capped at max_steps."""

        class InfiniteAgent(BaseAgent):
            def act(self, observation, task):
                return {"thought": "loop", "tool": "navigate", "params": {"url": "https://flight-booking.sim/ticket"}}
            def reset(self):
                pass

        env = MockWebEnvironment()
        harness = AgentEvaluationHarness(InfiniteAgent(), env, max_steps=3)
        validator = WebValidator()
        result = harness.evaluate("go", validator)
        assert len(result.trace) == 3

    def test_legacy_callable_validator(self, web_harness):
        def legacy(state):
            return True, 99

        result = web_harness.evaluate("buy ticket", legacy)
        assert result.success is True
        assert result.score == 99

    def test_failed_validation(self):
        env = MockWebEnvironment()
        agent = MockWebAgent()
        harness = AgentEvaluationHarness(agent, env, max_steps=10)
        # Expect 2 tickets but agent only buys 1
        validator = WebValidator(expected_tickets=2, expected_balance=400)
        result = harness.evaluate("buy ticket", validator)
        assert result.success is False
        assert result.score == 0.0


class TestHarnessTimeout:
    def test_timeout_stops_evaluation(self):
        """With a very short timeout, evaluation should stop early."""

        class SlowAgent(BaseAgent):
            def __init__(self):
                self.step = 0
            def act(self, observation, task):
                import time
                time.sleep(0.1)
                self.step += 1
                return {"thought": "slow", "tool": "navigate", "params": {"url": "https://flight-booking.sim/ticket"}}
            def reset(self):
                self.step = 0

        env = MockWebEnvironment()
        harness = AgentEvaluationHarness(SlowAgent(), env, max_steps=100, timeout=0.15)
        result = harness.evaluate("go", WebValidator())
        # Should have been cut short by timeout
        assert len(result.trace) < 100


class TestHarnessMultiAgent:
    def test_multi_agent_phases(self, code_env, code_validator):
        from harness_project.agents.code_agent import CodeAgent
        from harness_project.agents.review_agent import ReviewAgent

        coder = CodeAgent()
        reviewer = ReviewAgent()
        harness = AgentEvaluationHarness([coder, reviewer], code_env, max_steps=5)
        result = harness.evaluate("write and test code", code_validator)
        assert result.success is True
        # Coder: write + finish = 2 steps, Reviewer: run_test + finish = 2 steps
        assert len(result.trace) == 4
