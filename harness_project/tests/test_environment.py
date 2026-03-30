"""Tests for environment classes."""

import pytest
from harness_project.environments.web_env import MockWebEnvironment
from harness_project.environments.code_env import CodeEnvironment


class TestMockWebEnvironment:
    def test_initial_state(self, web_env):
        state = web_env.get_state()
        assert state["current_url"] == "about:blank"
        assert state["purchased_tickets"] == 0
        assert state["wallet_balance"] == 1000

    def test_navigate_valid_url(self, web_env):
        result = web_env.execute("navigate", {"url": "https://flight-booking.sim/ticket"})
        assert "Successfully navigated" in result
        assert web_env.get_state()["current_url"] == "https://flight-booking.sim/ticket"

    def test_navigate_invalid_url(self, web_env):
        result = web_env.execute("navigate", {"url": "https://unknown.com"})
        assert "404 Not Found" in result
        assert web_env.get_state()["current_url"] == "about:blank"

    def test_click_buy_ticket(self, web_env):
        web_env.execute("navigate", {"url": "https://flight-booking.sim/ticket"})
        result = web_env.execute("click", {"selector": "#buy-ticket-btn"})
        assert "Ticket purchased" in result
        state = web_env.get_state()
        assert state["purchased_tickets"] == 1
        assert state["wallet_balance"] == 700

    def test_click_nonexistent_element(self, web_env):
        web_env.execute("navigate", {"url": "https://flight-booking.sim/ticket"})
        result = web_env.execute("click", {"selector": "#nonexistent"})
        assert "Error" in result

    def test_click_on_blank_page(self, web_env):
        result = web_env.execute("click", {"selector": "#buy-ticket-btn"})
        assert "Error" in result

    def test_unknown_action(self, web_env):
        result = web_env.execute("unknown_tool", {})
        assert "Unknown action" in result

    def test_multiple_purchases(self, web_env):
        web_env.execute("navigate", {"url": "https://flight-booking.sim/ticket"})
        web_env.execute("click", {"selector": "#buy-ticket-btn"})
        web_env.execute("click", {"selector": "#buy-ticket-btn"})
        state = web_env.get_state()
        assert state["purchased_tickets"] == 2
        assert state["wallet_balance"] == 400

    def test_reset(self, web_env):
        web_env.execute("navigate", {"url": "https://flight-booking.sim/ticket"})
        web_env.execute("click", {"selector": "#buy-ticket-btn"})
        web_env.reset()
        state = web_env.get_state()
        assert state["purchased_tickets"] == 0
        assert state["wallet_balance"] == 1000


class TestCodeEnvironment:
    def test_write_and_read_file(self, code_env):
        code_env.execute("write_file", {"filename": "test.py", "content": "print(1)"})
        result = code_env.execute("read_file", {"filename": "test.py"})
        assert result == "print(1)"

    def test_read_nonexistent_file(self, code_env):
        result = code_env.execute("read_file", {"filename": "missing.py"})
        assert "Error" in result

    def test_run_test_pass(self, code_env):
        code_env.execute("write_file", {"filename": "app.py", "content": "print('hello world')"})
        result = code_env.execute("run_test", {"filename": "app.py"})
        assert "Test Passed" in result

    def test_run_test_fail(self, code_env):
        code_env.execute("write_file", {"filename": "app.py", "content": "print('goodbye')"})
        result = code_env.execute("run_test", {"filename": "app.py"})
        assert "Test Failed" in result

    def test_get_state(self, code_env):
        code_env.execute("write_file", {"filename": "a.py", "content": "x"})
        state = code_env.get_state()
        assert "a.py" in state["files"]
        assert state["total_operations"] == 1

    def test_reset(self, code_env):
        code_env.execute("write_file", {"filename": "a.py", "content": "x"})
        code_env.reset()
        assert code_env.get_state()["files"] == {}

    def test_unknown_tool(self, code_env):
        result = code_env.execute("delete_file", {"filename": "a.py"})
        assert "Unknown Tool" in result
