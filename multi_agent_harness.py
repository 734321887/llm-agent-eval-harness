import logging
import json

logging.basicConfig(level=logging.INFO, format='%(message)s')

class HarnessEnvironment:
    """模拟的测试沙盒环境"""
    def __init__(self):
        self.files = {}
        self.logs = []

    def execute(self, tool_name, params):
        self.logs.append({"tool": tool_name, "params": params})
        if tool_name == "write_file":
            self.files[params['filename']] = params['content']
            return f"Success: {params['filename']} saved."
        elif tool_name == "read_file":
            return self.files.get(params['filename'], "Error: File not found.")
        elif tool_name == "run_test":
            if "hello" in self.files.get("app.py", ""):
                return "Test Passed: Output is Hello World"
            return "Test Failed: Incorrect output"
        return "Unknown Tool"

class CoderAgent:
    """负责编写代码的智能体"""
    def __init__(self):
        self.step = 0
    def act(self, observation):
        self.step += 1
        if self.step == 1:
            return {"thought": "I will write the app.py script.", "tool": "write_file", "params": {"filename": "app.py", "content": "print('hello world')"}}
        return {"thought": "My job is done.", "tool": "finish", "params": {}}

class ReviewerAgent:
    """负责测试和审查的智能体"""
    def __init__(self):
        self.step = 0
    def act(self, observation):
        self.step += 1
        if self.step == 1:
            return {"thought": "I will run the test on app.py.", "tool": "run_test", "params": {"filename": "app.py"}}
        return {"thought": "Testing complete.", "tool": "finish", "params": {}}

class MultiAgentHarness:
    """多智能体协同评估框架"""
    def __init__(self, env):
        self.env = env
        self.trace = []

    def run(self, coder, reviewer):
        logging.info("=== 🚀 STARTING MULTI-AGENT HARNESS ===")
        
        # Coder Phase
        logging.info("\n[Phase 1: Coder Agent Execution]")
        obs = "Start coding"
        for _ in range(3):
            action = coder.act(obs)
            self.trace.append({"agent": "coder", "action": action})
            logging.info(f"Coder Thought: {action['thought']}")
            if action['tool'] == 'finish': break
            obs = self.env.execute(action['tool'], action['params'])
            logging.info(f"Env: {obs}")

        # Reviewer Phase
        logging.info("\n[Phase 2: Reviewer Agent Execution]")
        obs = "Please verify the code."
        for _ in range(3):
            action = reviewer.act(obs)
            self.trace.append({"agent": "reviewer", "action": action})
            logging.info(f"Reviewer Thought: {action['thought']}")
            if action['tool'] == 'finish': break
            obs = self.env.execute(action['tool'], action['params'])
            logging.info(f"Env: {obs}")

        # Evaluation
        logging.info("\n=== 📊 EVALUATION RESULTS ===")
        success = "Test Passed" in obs
        score = 100 if success else 0
        logging.info(f"Final Score: {score}/100")
        logging.info(f"Files in Env: {list(self.env.files.keys())}")
        logging.info(f"Total Steps Traced: {len(self.trace)}")

if __name__ == "__main__":
    env = HarnessEnvironment()
    coder = CoderAgent()
    reviewer = ReviewerAgent()
    
    harness = MultiAgentHarness(env)
    harness.run(coder, reviewer)
