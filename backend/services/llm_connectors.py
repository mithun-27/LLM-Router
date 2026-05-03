import httpx
import time
import ollama
import os
from dotenv import load_dotenv
from typing import Dict, Any

load_dotenv()

class OpenRouterConnector:
    API_KEY = os.getenv("OPENROUTER_API_KEY")

    BASE_URL = "https://openrouter.ai/api/v1/chat/completions"

    @staticmethod
    def generate_response(model_name: str, query: str) -> Dict[str, Any]:
        start_time = time.time()
        
        headers = {
            "Authorization": f"Bearer {OpenRouterConnector.API_KEY}",
            "HTTP-Referer": "http://localhost:3000",
            "X-Title": "Smart LLM Router",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": model_name,
            "messages": [{"role": "user", "content": query}]
        }

        try:
            with httpx.Client(timeout=60.0) as client:
                response = client.post(OpenRouterConnector.BASE_URL, headers=headers, json=data)
                response.raise_for_status()
                result = response.json()
                
                content = result['choices'][0]['message']['content']
                latency = time.time() - start_time
                
                usage = result.get('usage', {})
                prompt_tokens = usage.get('prompt_tokens', len(query) // 4)
                completion_tokens = usage.get('completion_tokens', len(content) // 4)
                total_tokens = prompt_tokens + completion_tokens
                
                # Mock cost differentiation
                if "minimax" in model_name:
                    cost = total_tokens * 0.0002
                else:
                    cost = total_tokens * 0.00005
                
                return {
                    "response": content,
                    "latency": latency,
                    "tokens": total_tokens,
                    "cost": cost,
                    "model": model_name
                }
        except Exception as e:
            print(f"OpenRouter Error: {e}")
            raise Exception(f"OpenRouter error: {str(e)}")

class OllamaConnector:
    @staticmethod
    def generate_response(model_name: str, query: str) -> Dict[str, Any]:
        start_time = time.time()
        try:
            response = ollama.chat(model=model_name, messages=[
                {'role': 'user', 'content': query},
            ])
            latency = time.time() - start_time
            
            content = response['message']['content']
            tokens = (len(query) + len(content)) // 4
            
            # Local models are cheapest
            cost = tokens * 0.00001 
            
            return {
                "response": content,
                "latency": latency,
                "tokens": tokens,
                "cost": cost,
                "model": model_name
            }
        except Exception as e:
            print(f"Ollama Error: {e}")
            raise Exception(f"Ollama error: {str(e)}")
