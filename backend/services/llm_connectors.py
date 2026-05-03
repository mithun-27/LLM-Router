import httpx
import time
import ollama
import os
import json
from dotenv import load_dotenv
from typing import Dict, Any, Generator

load_dotenv()

class OpenRouterConnector:
    API_KEY = os.getenv("OPENROUTER_API_KEY")
    BASE_URL = "https://openrouter.ai/api/v1/chat/completions"

    @staticmethod
    def generate_response_stream(model_name: str, query: str) -> Generator[str, None, None]:
        headers = {
            "Authorization": f"Bearer {OpenRouterConnector.API_KEY}",
            "HTTP-Referer": "http://localhost:5173",
            "X-Title": "Smart LLM Router",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": model_name,
            "messages": [{"role": "user", "content": query}],
            "stream": True
        }

        try:
            with httpx.stream("POST", OpenRouterConnector.BASE_URL, headers=headers, json=data, timeout=60.0) as response:
                for line in response.iter_lines():
                    if line:
                        if line.startswith("data: "):
                            line = line[6:]
                        if line == "[DONE]":
                            break
                        try:
                            chunk = json.loads(line)
                            if "error" in chunk:
                                print(f"OpenRouter API Error: {chunk['error']}")
                                yield f"API Error: {chunk['error'].get('message')}"
                                break
                            content = chunk['choices'][0]['delta'].get('content', '')
                            if content:
                                yield content
                        except Exception as e:
                            print(f"Chunk parsing error: {e} | Line: {line}")
                            continue

        except Exception as e:
            print(f"OpenRouter Stream Error: {e}")
            yield f"Error: {str(e)}"

class OllamaConnector:
    @staticmethod
    def generate_response_stream(model_name: str, query: str) -> Generator[str, None, None]:
        try:
            # Using ollama library for streaming
            stream = ollama.chat(
                model=model_name,
                messages=[{'role': 'user', 'content': query}],
                stream=True,
            )
            for chunk in stream:
                yield chunk['message']['content']
        except Exception as e:
            print(f"Ollama Stream Error: {e}")
            yield f"Error: {str(e)}"
