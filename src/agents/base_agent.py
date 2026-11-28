from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import httpx
from src.config import settings


class BaseAgent(ABC):
    def __init__(self, agent_name: str, role_title: str):
        self.agent_name = agent_name
        self.role_title = role_title
        self.gemini_key = settings.GEMINI_API_KEY
        self.github_token = settings.GITHUB_TOKEN

    @abstractmethod
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executes the agent's analytical mission and returns structured report output.
        """
        pass

    async def _call_llm_if_available(self, prompt: str, system_instruction: str = "") -> str:
        """
        Calls Gemini API if GEMINI_API_KEY is available, or provides a rich heuristic template.
        """
        if not self.gemini_key:
            return ""

        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={self.gemini_key}"
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": f"System Context: {system_instruction}\n\nTask: {prompt}"}
                    ]
                }
            ],
            "generationConfig": {
                "temperature": 0.2,
                "maxOutputTokens": 2048,
            },
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    candidates = data.get("candidates", [])
                    if candidates:
                        parts = candidates[0].get("content", {}).get("parts", [])
                        if parts:
                            return parts[0].get("text", "")
        except Exception as e:
            print(f"[{self.agent_name} LLM Error] {e}")

        return ""
