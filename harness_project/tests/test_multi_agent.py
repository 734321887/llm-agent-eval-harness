"""Tests for multi-agent scenarios."""

import sys
import os
import pytest

# Ensure root is on path for multi_agent_harness import
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from multi_agent_harness import (
    HarnessEnvironment,
    CoderAgent,
    ReviewerAgent,
    MultiAgentHarness,
)
from harness_project.environments.multi_agent_env import MultiAgentEnvironment
from harness_project.environments.code_env import CodeEnvironment


class TestOriginalMultiAgentHarness:
    """Tests for the original multi_agent_harness.py classes."""

    def test_coder_writes_file(self):
        env = HarnessEnvironment()
        coder = CoderAgent()
        action = coder.act("Start coding")
        assert action["tool"] == "write_file"
        result = env.execute(action["tool"], action["params"])
        assert "Success" in result
        assert "app.py" in env.files

    def test_reviewer_runs_test(self):
        env = HarnessEnvironment()
        env.files["app.py"] = "print('hello world')"
        reviewer = ReviewerAgent()
        action = reviewer.act("Please verify")
        assert action["tool"] == "run_test"
        result = env.execute(action["tool"], action["params"])
        assert "Test Passed" in result

    def test_full_pipeline(self):
        env = HarnessEnvironment()
        coder = CoderAgent()
        reviewer = ReviewerAgent()
        harness = MultiAgentHarness(env)
        harness.run(coder, reviewer)
        # After run, app.py should exist and trace should have entries
        assert "app.py" in env.files
        assert len(harness.trace) >= 2

    def test_coder_finishes(self):
        coder = CoderAgent()
        coder.act("start")  # step 1: write
        action = coder.act("saved")  # step 2: finish
        assert action["tool"] == "finish"

    def test_reviewer_finishes(self):
        reviewer = ReviewerAgent()
        reviewer.act("verify")  # step 1: run test
        action = reviewer.act("passed")  # step 2: finish
        assert action["tool"] == "finish"


class TestMultiAgentEnvironmentWrapper:
    def test_tracks_agent_actions(self):
        inner = CodeEnvironment()
        multi_env = MultiAgentEnvironment(inner)

        multi_env.set_current_agent("CoderAgent")
        multi_env.execute("write_file", {"filename": "a.py", "content": "x"})

        multi_env.set_current_agent("ReviewerAgent")
        multi_env.execute("run_test", {"filename": "a.py"})

        state = multi_env.get_state()
        assert state["total_agent_actions"] == 2
        assert state["action_log"][0]["agent"] == "CoderAgent"
        assert state["action_log"][1]["agent"] == "ReviewerAgent"

    def test_delegates_to_inner(self):
        inner = CodeEnvironment()
        multi_env = MultiAgentEnvironment(inner)
        multi_env.execute("write_file", {"filename": "b.py", "content": "hello"})
        assert "b.py" in inner.files

    def test_reset_clears_all(self):
        inner = CodeEnvironment()
        multi_env = MultiAgentEnvironment(inner)
        multi_env.execute("write_file", {"filename": "c.py", "content": "x"})
        multi_env.reset()
        assert multi_env.get_state()["total_agent_actions"] == 0
        assert inner.files == {}
