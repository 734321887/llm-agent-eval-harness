"""Shared pytest fixtures for harness tests."""

import sys
import os
import pytest

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from harness_project.agents.web_agent import MockWebAgent
from harness_project.agents.code_agent import CodeAgent
from harness_project.agents.review_agent import ReviewAgent
from harness_project.environments.web_env import MockWebEnvironment
from harness_project.environments.code_env import CodeEnvironment
from harness_project.environments.multi_agent_env import MultiAgentEnvironment
from harness_project.validators.web_validator import WebValidator
from harness_project.validators.code_validator import CodeValidator
from harness_project.harness import AgentEvaluationHarness


@pytest.fixture
def web_agent():
    return MockWebAgent()


@pytest.fixture
def code_agent():
    return CodeAgent()


@pytest.fixture
def review_agent():
    return ReviewAgent()


@pytest.fixture
def web_env():
    return MockWebEnvironment()


@pytest.fixture
def code_env():
    return CodeEnvironment()


@pytest.fixture
def web_harness(web_agent, web_env):
    return AgentEvaluationHarness(web_agent, web_env, max_steps=10)


@pytest.fixture
def code_harness(code_agent, code_env):
    return AgentEvaluationHarness(code_agent, code_env, max_steps=10)


@pytest.fixture
def web_validator():
    return WebValidator(expected_tickets=1, expected_balance=700)


@pytest.fixture
def code_validator():
    return CodeValidator(expected_file="app.py", expected_content="hello")
