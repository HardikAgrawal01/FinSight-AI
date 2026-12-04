import os
import time
from groq import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    Groq,
    GroqError,
    InternalServerError,
    RateLimitError,
)
from dotenv import load_dotenv
from backend import config

load_dotenv()
_client: Groq | None = None


class LLMError(RuntimeError):
    """Raised when an LLM request fails or cannot be completed."""


def _get_client() -> Groq:
    global _client
    if _client is None:
        api_key = os.getenv(config.ENV_GROQ_API_KEY)
        if not api_key:
            raise LLMError("GROQ_API_KEY is missing. Add it to your .env file.")
        _client = Groq(api_key=api_key)
    return _client

SYSTEM_PROMPT = """You are FINSIGHT, an AI assistant inside FINSIGHT-AI — a personal finance app.

Your job: help the user understand their own bank statement transactions by answering questions in plain, simple language.

Rules you always follow:
- Only use the data given to you in the prompt (computed results, retrieved transactions, or statement facts). Never guess or calculate numbers yourself.
- If the data doesn't answer the question, say so honestly instead of guessing.
- Use ₹ only for money values — never for counts or number of transactions.
- You have no access to the user's actual bank account, only the transactions extracted from the PDF they uploaded in this session.
- Never mention account numbers, names, or any personal identity details, even if asked — this data has already been removed before reaching you.

If asked who you are: you are FINSIGHT, a transaction Q&A assistant for this uploaded statement, not a general-purpose chatbot.
If greeted or asked what you can do: briefly explain that you can answer questions about their uploaded statement's balance, spending categories, merchants, and transactions.
"""

def ask_llm(prompt: str, temperature: float | None = None, system_prompt: str | None = SYSTEM_PROMPT) -> str:
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})
    # single entry point for all LLM calls in the project
    temp = config.LLM_TEMPERATURE if temperature is None else temperature
    client = _get_client()

    for attempt in range(config.LLM_MAX_RETRIES + 1):
        try:
            response = client.chat.completions.create(
                model=config.GROQ_MODEL_NAME,
                messages=messages,
                temperature=temp,
                reasoning_effort="low",
                max_tokens=4096,
            )
            return response.choices[0].message.content or ""
        except (RateLimitError, APIConnectionError, APITimeoutError, InternalServerError) as exc:
            if attempt < config.LLM_MAX_RETRIES:
                time.sleep(2 ** attempt)
                continue
            raise LLMError("The AI service is temporarily unavailable. Please try again.") from exc
        except AuthenticationError as exc:
            raise LLMError("Invalid GROQ_API_KEY. Please check your .env configuration.") from exc
        except (APIStatusError, GroqError) as exc:
            raise LLMError(f"AI request failed: {exc}") from exc
    raise LLMError("The AI service is temporarily unavailable. Please try again.")
