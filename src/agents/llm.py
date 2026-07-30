"""Shared LLM client used by all agents."""
from langchain_anthropic import ChatAnthropic

from src.config import settings


def get_llm(temperature: float = 0.0) -> ChatAnthropic:
    return ChatAnthropic(
        model=settings.llm_model,
        api_key=settings.anthropic_api_key,
        temperature=temperature,
    )
