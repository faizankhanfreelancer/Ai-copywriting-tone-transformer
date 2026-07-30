"""
services/llm_service.py

Thin, provider-agnostic wrapper around the official OpenAI SDK and the
official Google GenAI SDK. Handles authentication, request construction,
timeouts, and translates provider-specific exceptions into a single
`LLMServiceError` with a friendly message for the UI layer.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

from config import (
    GOOGLE_API_KEY,
    GOOGLE_MODEL,
    OPENAI_API_KEY,
    OPENAI_MODEL,
    PROVIDER_GOOGLE,
    PROVIDER_OPENAI,
)
from utils.logger import get_logger

logger = get_logger(__name__)


class LLMServiceError(Exception):
    """Raised whenever the LLM call fails, with a user-friendly message."""


@dataclass
class LLMResponse:
    """Normalized response object returned regardless of provider."""

    text: str
    provider: str
    model: str
    duration_seconds: float


def _call_openai(prompt: str, temperature: float, top_p: float, max_tokens: int) -> LLMResponse:
    """Call the OpenAI Chat Completions API using the official SDK."""
    if not OPENAI_API_KEY:
        raise LLMServiceError(
            "No OpenAI API key found. Please set OPENAI_API_KEY in your .env file."
        )

    try:
        from openai import OpenAI
        from openai import (
            APIConnectionError,
            APITimeoutError,
            AuthenticationError,
            RateLimitError,
            APIStatusError,
        )
    except ImportError as exc:
        raise LLMServiceError(
            "The 'openai' package is not installed. Run: pip install openai"
        ) from exc

    client = OpenAI(api_key=OPENAI_API_KEY, timeout=30.0)
    start = time.perf_counter()

    try:
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
            top_p=top_p,
            max_tokens=max_tokens,
        )
    except AuthenticationError as exc:
        logger.error("OpenAI authentication failed: %s", exc)
        raise LLMServiceError(
            "Your OpenAI API key appears to be invalid. Please check your .env file."
        ) from exc
    except RateLimitError as exc:
        logger.error("OpenAI rate limit hit: %s", exc)
        raise LLMServiceError(
            "OpenAI rate limit reached. Please wait a moment and try again."
        ) from exc
    except APITimeoutError as exc:
        logger.error("OpenAI request timed out: %s", exc)
        raise LLMServiceError(
            "The request to OpenAI timed out. Please check your connection and try again."
        ) from exc
    except APIConnectionError as exc:
        logger.error("OpenAI connection error: %s", exc)
        raise LLMServiceError(
            "Could not connect to OpenAI. Please check your internet connection."
        ) from exc
    except APIStatusError as exc:
        logger.error("OpenAI API returned an error status: %s", exc)
        raise LLMServiceError(
            f"OpenAI returned an error (status {exc.status_code}). Please try again."
        ) from exc

    duration = time.perf_counter() - start

    if not response.choices or not response.choices[0].message.content:
        raise LLMServiceError(
            "The AI returned an empty response. Please try again or adjust your inputs."
        )

    text = response.choices[0].message.content.strip()
    logger.info("OpenAI generation completed in %.2fs", duration)
    return LLMResponse(text=text, provider=PROVIDER_OPENAI, model=OPENAI_MODEL, duration_seconds=duration)


def _call_google(prompt: str, temperature: float, top_p: float, max_tokens: int) -> LLMResponse:
    """Call the Google Gemini API using the official google-genai SDK."""
    if not GOOGLE_API_KEY:
        raise LLMServiceError(
            "No Google API key found. Please set GOOGLE_API_KEY in your .env file."
        )

    try:
        from google import genai
        from google.genai import types
        from google.genai.errors import APIError
    except ImportError as exc:
        raise LLMServiceError(
            "The 'google-genai' package is not installed. Run: pip install google-genai"
        ) from exc

    client = genai.Client(api_key=GOOGLE_API_KEY)
    start = time.perf_counter()

    try:
        response = client.models.generate_content(
            model=GOOGLE_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=temperature,
                top_p=top_p,
                max_output_tokens=max_tokens,
            ),
        )
    except APIError as exc:
        logger.error("Google GenAI API error: %s", exc)
        message = str(exc).lower()
        if "api key" in message or "unauthenticated" in message or "permission" in message:
            raise LLMServiceError(
                "Your Google API key appears to be invalid. Please check your .env file."
            ) from exc
        if "quota" in message or "rate" in message or "resource_exhausted" in message:
            raise LLMServiceError(
                "Google Gemini rate limit reached. Please wait a moment and try again."
            ) from exc
        if "timeout" in message or "deadline" in message:
            raise LLMServiceError(
                "The request to Google Gemini timed out. Please try again."
            ) from exc
        raise LLMServiceError(
            "Google Gemini returned an error. Please try again."
        ) from exc
    except Exception as exc:  # noqa: BLE001 - network/library errors vary by version
        logger.error("Unexpected error calling Google GenAI: %s", exc)
        raise LLMServiceError(
            "Could not connect to Google Gemini. Please check your internet connection."
        ) from exc

    duration = time.perf_counter() - start

    text = (getattr(response, "text", None) or "").strip()
    if not text:
        raise LLMServiceError(
            "The AI returned an empty response. Please try again or adjust your inputs."
        )

    logger.info("Google Gemini generation completed in %.2fs", duration)
    return LLMResponse(text=text, provider=PROVIDER_GOOGLE, model=GOOGLE_MODEL, duration_seconds=duration)


def generate_completion(
    provider: str,
    prompt: str,
    temperature: float,
    top_p: float,
    max_tokens: int,
) -> LLMResponse:
    """
    Route a prompt to the correct LLM provider and return a normalized
    LLMResponse. Raises LLMServiceError with a friendly message on any
    failure (bad key, network issue, rate limit, timeout, empty response).
    """
    logger.info(
        "Generating completion | provider=%s temperature=%.2f top_p=%.2f max_tokens=%d",
        provider,
        temperature,
        top_p,
        max_tokens,
    )

    if provider == PROVIDER_OPENAI:
        return _call_openai(prompt, temperature, top_p, max_tokens)
    if provider == PROVIDER_GOOGLE:
        return _call_google(prompt, temperature, top_p, max_tokens)

    raise LLMServiceError(f"Unknown AI provider selected: {provider}")
