"""End-to-end integration tests."""

import pytest
from harness_project.harness import AgentEvaluationHarness
from harness_project.agents.web_agent import MockWebAgent
from harness_project.agents.code_agent import CodeAgent
from harness_project.agents.review_agent import ReviewAgent
from harness_project.environments.web_env import MockWebEnvironment
from harness_project.environments.code_env import CodeEnvironment
from harness_project.validators.web_validator import WebValidator
from harness_project.validators.code_validator import CodeValidator
from harness_project.validators.composite_validator import CompositeValidator


class TestWebIntegration:
    def test_full_flight_booking(self):
        """Complete scenario: agent navigates, buys ticket, finishes."""
        env = MockWebEnvironment()
        agent = MockWebAgent()
        harness = AgentEvaluationHarness(agent, env, max_steps=10)
        validator = WebValidator(expected_tickets=1, expected_balance=700)

        result = harness.evaluate(
            "Navigate to the flight booking site and buy a ticket.",
            validator,
        )

        assert result.success is True
        assert result.score == 100.0
        assert result.metadata["final_state"]["purchased_tickets"] == 1
        assert result.metadata["final_state"]["wallet_balance"] == 700

    def test_flight_booking_wrong_expectations(self):
        """Validator expects 2 tickets but agent only buys 1."""
        env = MockWebEnvironment()
        agent = MockWebAgent()
        harness = AgentEvaluationHarness(agent, env, max_steps=10)
        validator = WebValidator(expected_tickets=2, expected_balance=400)

        result = harness.evaluate("Buy two tickets.", validator)
        assert result.success is False


class TestCodeIntegration:
    def test_full_code_write_and_review(self):
        """Coder writes code, reviewer tests it, validator checks."""
        env = CodeEnvironment()
        coder = CodeAgent(filename="app.py", content="print('hello world')")
        reviewer = ReviewAgent(filename="app.py")
        harness = AgentEvaluationHarness([coder, reviewer], env, max_steps=5)
        validator = CodeValidator(expected_file="app.py", expected_content="hello")

        result = harness.evaluate("Write and test a hello world program.", validator)
        assert result.success is True
        assert result.score == 100.0

    def test_code_missing_content(self):
        """Coder writes wrong content, validator catches it."""
        env = CodeEnvironment()
        coder = CodeAgent(filename="app.py", content="print('goodbye')")
        harness = AgentEvaluationHarness(coder, env, max_steps=5)
        validator = CodeValidator(expected_file="app.py", expected_content="hello")

        result = harness.evaluate("Write hello world.", validator)
        assert result.success is False
        assert result.score == 50.0  # File exists but wrong content


class TestCompositeValidatorIntegration:
    def test_composite_all_pass(self):
        env = CodeEnvironment()
        env.execute("write_file", {"filename": "app.py", "content": "hello"})
        env.execute("write_file", {"filename": "main.py", "content": "hello"})

        v1 = CodeValidator(expected_file="app.py", expected_content="hello")
        v2 = CodeValidator(expected_file="main.py", expected_content="hello")
        composite = CompositeValidator([v1, v2])

        result = composite.validate(env.get_state())
        assert result["success"] is True
        assert result["score"] == 100.0

    def test_composite_partial_fail(self):
        env = CodeEnvironment()
        env.execute("write_file", {"filename": "app.py", "content": "hello"})

        v1 = CodeValidator(expected_file="app.py", expected_content="hello")
        v2 = CodeValidator(expected_file="missing.py", expected_content="hello")
        composite = CompositeValidator([v1, v2])

        result = composite.validate(env.get_state())
        assert result["success"] is False
        assert result["score"] == 50.0  # average of 100 and 0
