import logging

class MockWebAgent:
    """
    Simulates an LLM-based Agent interacting with a browser environment.
    (In a real scenario, this would call an LLM API like GPT-4).
    """
    def __init__(self):
        self.step = 0

    def act(self, observation, task):
        self.step += 1
        
        # Hardcoded simulation of a WebAgent thinking process for purchasing a ticket
        if self.step == 1:
            return {
                "thought": "I need to go to the ticket booking website.",
                "tool": "navigate",
                "params": {"url": "https://flight-booking.sim/ticket"}
            }
        elif self.step == 2:
            return {
                "thought": "I am on the page. I should click the 'Buy Ticket' button.",
                "tool": "click",
                "params": {"selector": "#buy-ticket-btn"}
            }
        elif self.step == 3:
            return {
                "thought": "The ticket is bought. I am done.",
                "tool": "finish_task",
                "params": {}
            }
        else:
            return {"thought": "I don't know what to do.", "tool": "finish_task"}
