import logging

class MockWebEnvironment:
    """
    A simulated Browser Environment (similar to what WebArena might use).
    Tracks internal state like URL, loaded elements, and ticket purchases.
    """
    def __init__(self):
        self.state = {
            "current_url": "about:blank",
            "purchased_tickets": 0,
            "wallet_balance": 1000
        }
        self.pages = {
            "https://flight-booking.sim/ticket": {
                "elements": ["#buy-ticket-btn"]
            }
        }

    def execute(self, tool_name, params):
        if tool_name == "navigate":
            url = params.get("url")
            if url in self.pages:
                self.state["current_url"] = url
                return f"Successfully navigated to {url}. Loaded elements: {self.pages[url]['elements']}"
            return f"404 Not Found: {url}"
            
        elif tool_name == "click":
            selector = params.get("selector")
            current_page = self.pages.get(self.state["current_url"])
            if current_page and selector in current_page["elements"]:
                if selector == "#buy-ticket-btn":
                    self.state["purchased_tickets"] += 1
                    self.state["wallet_balance"] -= 300
                    return "Success: Ticket purchased. Wallet charged $300."
            return f"Error: Element {selector} not found on current page."
            
        else:
            return f"Unknown action: {tool_name}"

    def get_state(self):
        return self.state
