import re
import json
import httpx

from app.core.config import settings
from app.core.exceptions import ExternalAPIException
from app.schemas.ticket import TicketAIResponse


class LLaMAClient:
    def __init__(self):
        self.url = settings.llama_api_url
        self.timeout = settings.ai_api_timeout

    async def classify_ticket(self, text: str) -> TicketAIResponse:
        prompt = self._build_prompt(text)

        payload = {
            "model": "qwen2.5:1.5b",
            "prompt": prompt,
            "stream": False,
        }

        try:
            async with httpx.AsyncClient(
                timeout=httpx.Timeout(self.timeout),
                trust_env=False,
            ) as client:
                response = await client.post(self.url, json=payload)

            if response.status_code != 200:
                raise ExternalAPIException(
                    f"LLaMA API returned status {response.status_code}"
                )

            data = response.json()
            raw_output = data.get("response", "")

            # 🔑 Extract JSON safely from model output
            json_text = self._extract_json(raw_output)

            # 🔒 Normalize enums (CRITICAL)
            json_text["category"] = self._normalize_enum(
                json_text.get("category"),
                ["Billing", "Technical", "Account", "General"],
            )

            json_text["priority"] = self._normalize_enum(
                json_text.get("priority"),
                ["Low", "Medium", "High", "Critical"],
            )

            return TicketAIResponse(**json_text)

        except json.JSONDecodeError:
            raise ExternalAPIException("Invalid JSON returned by LLaMA")

        except httpx.RequestError:
            raise ExternalAPIException("Failed to connect to LLaMA service")

    # ---------- HELPERS ----------

    def _extract_json(self, text: str) -> dict:
        """
        Extract the first JSON object found in text.
        """
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            raise json.JSONDecodeError("No JSON object found", text, 0)

        return json.loads(match.group())

    def _normalize_enum(self, value: str, allowed: list[str]) -> str:
        """
        Normalize LLM enum output to allowed values.
        """
        if not isinstance(value, str):
            raise ExternalAPIException("Invalid enum type returned by LLaMA")

        value = value.strip()

        # Exact match
        if value in allowed:
            return value

        # Handle cases like "Billing | Technical | Account | General"
        for option in allowed:
            if option.lower() in value.lower():
                return option

        raise ExternalAPIException(
            f"Invalid enum value returned by LLaMA: {value}"
        )

    def _build_prompt(self, text: str) -> str:
        return f"""
You are an AI system that classifies customer support tickets.

Choose EXACTLY ONE value for each field.
Do NOT return multiple values.
Do NOT return explanations.
Return ONLY valid JSON.

Valid categories:
- Billing
- Technical
- Account
- General

Valid priorities:
- Low
- Medium
- High
- Critical

JSON format (no extra text):

{{
  "category": "Billing",
  "priority": "High",
  "confidence_score": 0.85
}}

Ticket:
{text}
"""
