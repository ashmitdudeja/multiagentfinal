"""Gemini LLM initialisation via LangChain."""

from langchain_google_genai import ChatGoogleGenerativeAI
from config import settings


def get_llm(temperature: float = 0.3) -> ChatGoogleGenerativeAI:
    """Return a configured Gemini LLM instance.

    Each agent can override temperature:
    - Orchestrator / Analyst / Fact-Checker: 0.1 (deterministic)
    - Writer: 0.5 (more creative)
    - Researcher: 0.2 (focused queries)
    """
    return ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,
        google_api_key=settings.GOOGLE_API_KEY,
        temperature=temperature,
        max_retries=2,
    )
