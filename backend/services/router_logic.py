import re

class QueryClassifier:
    @staticmethod
    def classify(query: str) -> str:
        length = len(query)
        complex_keywords = [r"explain", r"analyze", r"calculate", r"write a", r"code", r"architect", r"deep dive"]
        medium_keywords = [r"summary", r"list", r"how to", r"tell me about"]
        
        if length > 500 or any(re.search(kw, query.lower()) for kw in complex_keywords):
            return "Complex"
        elif length > 100 or any(re.search(kw, query.lower()) for kw in medium_keywords):
            return "Medium"
        else:
            return "Simple"

class RoutingEngine:
    # Model mapping with provider info
    ROUTING_CONFIG = {
        "Simple": {"model": "qwen2.5:3b", "provider": "ollama"},
        "Medium": {"model": "google/gemma-4-26b-a4b-it:free", "provider": "openrouter"},
        "Complex": {"model": "minimax/minimax-m2.5:free", "provider": "openrouter"}
    }

    @staticmethod
    def get_route(complexity: str):
        return RoutingEngine.ROUTING_CONFIG.get(complexity, RoutingEngine.ROUTING_CONFIG["Simple"])
