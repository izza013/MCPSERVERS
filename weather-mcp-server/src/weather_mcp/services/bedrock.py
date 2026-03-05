"""AWS Bedrock wrapper for weather insights."""

from __future__ import annotations

import json

import boto3
from botocore.exceptions import BotoCoreError, ClientError

from weather_mcp.config.settings import get_settings


class BedrockServiceError(Exception):
    """Raised when Bedrock invocation fails."""


class BedrockInsightService:
    def __init__(self) -> None:
        settings = get_settings()
        session = boto3.Session(
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
            region_name=settings.aws_region,
        )
        self._client = session.client("bedrock-runtime")
        self._model_id = settings.bedrock_model_id

    async def generate_weather_insight(self, weather_summary: str, question: str) -> str:
        prompt = (
            "You are a practical weather assistant. Keep your response short and useful.\n"
            f"Weather data:\n{weather_summary}\n\n"
            f"User question: {question}"
        )

        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 300,
            "temperature": 0.2,
            "messages": [{"role": "user", "content": [{"type": "text", "text": prompt}]}],
        }

        try:
            response = self._client.invoke_model(modelId=self._model_id, body=json.dumps(body))
            payload = json.loads(response["body"].read())
            text_chunks = payload.get("content", [])
            return "\n".join(chunk.get("text", "") for chunk in text_chunks if chunk.get("type") == "text").strip()
        except (BotoCoreError, ClientError, KeyError, json.JSONDecodeError) as exc:
            raise BedrockServiceError(f"Bedrock request failed: {exc}") from exc
