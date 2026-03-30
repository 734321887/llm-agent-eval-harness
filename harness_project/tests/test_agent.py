"""Tests for agent classes."""

import pytest
from harness_project.agents.web_agent import MockWebAgent
from harness_project.agents.code_agent import CodeAgent
from harness_project.agents.review_agent import ReviewAgent


class TestMockWebAgent:
    def test_action_sequence(self, web_agent):
        a1 = web_agent.act("booted", "buy ticket")
        assert a1["tool"] == "navigate"
        assert "url" in a1["params"]

        a2 = web_agent.act("navigated", "buy ticket")
        assert a2["tool"] == "click"
        assert "selector" in a2["params"]

        a3 = web_agent.act("purchased", "buy ticket")
        assert a3["tool"] == "finish_task"

    def test_extra_steps_finish(self, web_agent):
        for _ in range(3):
            web_agent.act("obs", "task")
        a4 = web_agent.act("obs", "task")
        assert a4["tool"] == "finish_task"

    def test_action_has_thought(self, web_agent):
        action = web_agent.act("obs", "task")
        assert "thought" in action
        assert isinstance(action["thought"], str)

    def test_reset(self, web_agent):
        web_agent.act("obs", "task")
        web_agent.reset()
        a1 = web_agent.act("obs", "task")
        assert a1["tool"] == "navigate"


class TestCodeAgent:
    def test_writes_file(self, code_agent):
        action = code_agent.act("start", "write code")
        assert action["tool"] == "write_file"
        assert action["params"]["filename"] == "app.py"

    def test_finishes_after_write(self, code_agent):
        code_agent.act("start", "write code")
        action = code_agent.act("saved", "write code")
        assert action["tool"] == "finish_task"

    def test_custom_filename(self):
        agent = CodeAgent(filename="main.py", content="x = 1")
        action = agent.act("start", "task")
        assert action["params"]["filename"] == "main.py"
        assert action["params"]["content"] == "x = 1"

    def test_reset(self, code_agent):
        code_agent.act("start", "task")
        code_agent.reset()
        action = code_agent.act("start", "task")
        assert action["tool"] == "write_file"


class TestReviewAgent:
    def test_runs_test(self, review_agent):
        action = review_agent.act("start", "review")
        assert action["tool"] == "run_test"

    def test_finishes_after_test(self, review_agent):
        review_agent.act("start", "review")
        action = review_agent.act("passed", "review")
        assert action["tool"] == "finish_task"

    def test_reset(self, review_agent):
        review_agent.act("start", "task")
        review_agent.reset()
        action = review_agent.act("start", "task")
        assert action["tool"] == "run_test"
