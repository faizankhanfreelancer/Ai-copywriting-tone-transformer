"""
services/generator.py

Business logic layer that sits between the Streamlit UI and the LLM
service. Responsible for building prompts, invoking the LLM, and computing
derived content metrics (word count, character count, reading time).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import datetime
from typing import List

from prompts.marketing_prompt import (
    build_cta_prompt,
    build_hashtag_prompt,
    build_headline_prompt,
    build_marketing_prompt,
)
from services.llm_service import LLMResponse, LLMServiceError, generate_completion
from utils.logger import get_logger

logger = get_logger(__name__)

WORDS_PER_MINUTE = 200


@dataclass
class ContentStats:
    """Derived, presentation-ready statistics about a piece of generated copy."""

    character_count: int
    word_count: int
    reading_time_seconds: int

    @property
    def reading_time_display(self) -> str:
        if self.reading_time_seconds < 60:
            return f"{self.reading_time_seconds} sec read"
        minutes = math.ceil(self.reading_time_seconds / 60)
        return f"{minutes} min read"


@dataclass
class GenerationResult:
    """Everything the UI needs to render one generation."""

    content: str
    stats: ContentStats
    provider: str
    model: str
    duration_seconds: float
    prompt_used: str
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


def compute_stats(text: str) -> ContentStats:
    """Compute character count, word count, and estimated reading time."""
    stripped = text.strip()
    char_count = len(stripped)
    word_count = len(stripped.split()) if stripped else 0
    reading_seconds = max(1, round((word_count / WORDS_PER_MINUTE) * 60))
    return ContentStats(
        character_count=char_count,
        word_count=word_count,
        reading_time_seconds=reading_seconds,
    )


def generate_marketing_copy(
    product_name: str,
    description: str,
    audience: str,
    platform: str,
    tone: str,
    length: str,
    include_cta: bool,
    include_emoji: bool,
    provider: str,
    temperature: float,
    top_p: float,
    max_tokens: int,
    extra_notes: str = "",
) -> GenerationResult:
    """
    Full pipeline: build the dynamic prompt, call the LLM, and package the
    result with computed stats. Raises LLMServiceError on failure (caught
    by the UI layer to display a friendly message).
    """
    prompt = build_marketing_prompt(
        product_name=product_name,
        description=description,
        audience=audience,
        platform=platform,
        tone=tone,
        length=length,
        include_cta=include_cta,
        include_emoji=include_emoji,
        extra_notes=extra_notes,
    )

    logger.info("Built marketing prompt for product '%s' on platform '%s'", product_name, platform)

    response: LLMResponse = generate_completion(
        provider=provider,
        prompt=prompt,
        temperature=temperature,
        top_p=top_p,
        max_tokens=max_tokens,
    )

    stats = compute_stats(response.text)

    return GenerationResult(
        content=response.text,
        stats=stats,
        provider=response.provider,
        model=response.model,
        duration_seconds=response.duration_seconds,
        prompt_used=prompt,
    )


def generate_hashtags(
    product_name: str,
    description: str,
    platform: str,
    provider: str,
    temperature: float,
    top_p: float,
) -> List[str]:
    """Generate a standalone list of hashtags for the product/platform."""
    prompt = build_hashtag_prompt(product_name, description, platform)
    response = generate_completion(
        provider=provider,
        prompt=prompt,
        temperature=temperature,
        top_p=top_p,
        max_tokens=150,
    )
    tags = [tag for tag in response.text.split() if tag.startswith("#")]
    return tags


def generate_headlines(
    product_name: str,
    description: str,
    tone: str,
    provider: str,
    temperature: float,
    top_p: float,
) -> List[str]:
    """Generate a list of alternative headline options."""
    prompt = build_headline_prompt(product_name, description, tone)
    response = generate_completion(
        provider=provider,
        prompt=prompt,
        temperature=temperature,
        top_p=top_p,
        max_tokens=250,
    )
    lines = [
        line.strip(" .-\t")
        for line in response.text.splitlines()
        if line.strip()
    ]
    cleaned = []
    for line in lines:
        # Strip a leading "1." / "1)" / "-" style list marker.
        parts = line.split(".", 1)
        if len(parts) == 2 and parts[0].strip().isdigit():
            cleaned.append(parts[1].strip())
        else:
            cleaned.append(line)
    return cleaned


def generate_ctas(
    product_name: str,
    platform: str,
    tone: str,
    provider: str,
    temperature: float,
    top_p: float,
) -> List[str]:
    """Generate a list of alternative call-to-action phrases."""
    prompt = build_cta_prompt(product_name, platform, tone)
    response = generate_completion(
        provider=provider,
        prompt=prompt,
        temperature=temperature,
        top_p=top_p,
        max_tokens=150,
    )
    lines = [line.strip(" .-\t") for line in response.text.splitlines() if line.strip()]
    cleaned = []
    for line in lines:
        parts = line.split(".", 1)
        if len(parts) == 2 and parts[0].strip().isdigit():
            cleaned.append(parts[1].strip())
        else:
            cleaned.append(line)
    return cleaned


__all__ = [
    "ContentStats",
    "GenerationResult",
    "compute_stats",
    "generate_marketing_copy",
    "generate_hashtags",
    "generate_headlines",
    "generate_ctas",
    "LLMServiceError",
]
