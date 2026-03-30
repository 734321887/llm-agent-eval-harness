"""Demo script showing both web and code evaluation scenarios."""

import logging
import json
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from harness_project.harness import AgentEvaluationHarness
from harness_project.agents.web_agent import MockWebAgent
from harness_project.agents.code_agent import CodeAgent
from harness_project.agents.review_agent import ReviewAgent
from harness_project.environments.web_env import MockWebEnvironment
from harness_project.environments.code_env import CodeEnvironment
from harness_project.environments.multi_agent_env import MultiAgentEnvironment
from harness_project.validators.web_validator import WebValidator
from harness_project.validators.code_validator import CodeValidator

logging.basicConfig(level=logging.INFO, format="%(message)s")


def demo_web_evaluation():
    """Demo 1: Web agent books a flight ticket."""
    logging.info("=" * 60)
    logging.info("DEMO 1: Web Agent - Flight Ticket Booking")
    logging.info("=" * 60)

    env = MockWebEnvironment()
    agent = MockWebAgent()
    harness = AgentEvaluationHarness(agent, env, max_steps=10)

    validator = WebValidator(expected_tickets=1, expected_balance=700)
    result = harness.evaluate(
        "Navigate to the flight booking site and buy a ticket.",
        validator,
    )

    logging.info(f"\nSuccess: {result.success}")
    logging.info(f"Score: {result.score}")
    logging.info(f"Steps: {result.metadata['trace_length']}")
    logging.info(f"Details: {result.metadata['details']}")
    return result


def demo_code_evaluation():
    """Demo 2: Code agent writes code, review agent tests it."""
    logging.info("\n" + "=" * 60)
    logging.info("DEMO 2: Multi-Agent - Code Writing & Review")
    logging.info("=" * 60)

    env = CodeEnvironment()
    coder = CodeAgent(filename="app.py", content="print('hello world')")
    reviewer = ReviewAgent(filename="app.py")

    harness = AgentEvaluationHarness([coder, reviewer], env, max_steps=5)

    validator = CodeValidator(expected_file="app.py", expected_content="hello")
    result = harness.evaluate(
        "Write a hello world program and verify it works.",
        validator,
    )

    logging.info(f"\nSuccess: {result.success}")
    logging.info(f"Score: {result.score}")
    logging.info(f"Steps: {result.metadata['trace_length']}")
    logging.info(f"Details: {result.metadata['details']}")
    return result


def demo_legacy_validator():
    """Demo 3: Using a legacy callable validator (backward compatibility)."""
    logging.info("\n" + "=" * 60)
    logging.info("DEMO 3: Legacy Callable Validator")
    logging.info("=" * 60)

    env = MockWebEnvironment()
    agent = MockWebAgent()
    harness = AgentEvaluationHarness(agent, env, max_steps=10)

    def legacy_validator(state):
        success = state["purchased_tickets"] == 1 and state["wallet_balance"] == 700
        return success, 100 if success else 0

    result = harness.evaluate(
        "Navigate to the flight booking site and buy a ticket.",
        legacy_validator,
    )

    logging.info(f"\nSuccess: {result.success}, Score: {result.score}")
    return result


if __name__ == "__main__":
    r1 = demo_web_evaluation()
    r2 = demo_code_evaluation()
    r3 = demo_legacy_validator()

    logging.info("\n" + "=" * 60)
    logging.info("ALL DEMOS COMPLETE")
    logging.info(f"Web:    {'PASS' if r1.success else 'FAIL'}")
    logging.info(f"Code:   {'PASS' if r2.success else 'FAIL'}")
    logging.info(f"Legacy: {'PASS' if r3.success else 'FAIL'}")
