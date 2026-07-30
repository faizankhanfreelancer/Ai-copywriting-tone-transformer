"""
config.py

Central configuration for the Automated Copywriting & Tone Transformer.
Holds environment variable loading, app-wide constants, dropdown options,
and default model parameters. No secrets are hardcoded here — they are
always read from environment variables via python-dotenv.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import List

from dotenv import load_dotenv

# Load variables from a local .env file (if present) into the environment.
load_dotenv()


# --------------------------------------------------------------------------- #
# API Keys (never hardcoded — always pulled from the environment)
# --------------------------------------------------------------------------- #
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")


# --------------------------------------------------------------------------- #
# App metadata
# --------------------------------------------------------------------------- #
APP_TITLE = "Automated Copywriting & Tone Transformer"
APP_SUBTITLE = (
    "Turn a raw product description into polished, platform-ready marketing "
    "copy — instantly, in the tone you choose."
)
APP_ICON = "🪄"

# --------------------------------------------------------------------------- #
# AI Providers
# --------------------------------------------------------------------------- #
PROVIDER_OPENAI = "OpenAI"
PROVIDER_GOOGLE = "Google Gemini"
AI_PROVIDERS: List[str] = [PROVIDER_OPENAI, PROVIDER_GOOGLE]

OPENAI_MODEL = "gpt-4o-mini"
GOOGLE_MODEL = "gemini-2.0-flash"

# --------------------------------------------------------------------------- #
# Dropdown option sets
# --------------------------------------------------------------------------- #
PLATFORMS: List[str] = [
    "LinkedIn",
    "Instagram",
    "Facebook",
    "Twitter/X",
    "Email",
    "Website",
    "YouTube",
    "TikTok",
]

TONES: List[str] = [
    "Professional",
    "Friendly",
    "Luxury",
    "Funny",
    "Persuasive",
    "Minimal",
    "Bold",
    "Formal",
    "Casual",
    "Confident",
]

LENGTHS: List[str] = ["Short", "Medium", "Long"]

# --------------------------------------------------------------------------- #
# Default model parameters (overridden by sidebar sliders at runtime)
# --------------------------------------------------------------------------- #
DEFAULT_TEMPERATURE = 0.8
DEFAULT_TOP_P = 1.0
DEFAULT_MAX_TOKENS = 800

MIN_TEMPERATURE = 0.0
MAX_TEMPERATURE = 1.5

MIN_TOP_P = 0.1
MAX_TOP_P = 1.0

MIN_MAX_TOKENS = 100
MAX_MAX_TOKENS = 2000

# --------------------------------------------------------------------------- #
# Logging
# --------------------------------------------------------------------------- #
LOG_FILE = "app.log"
LOG_LEVEL = "INFO"


@dataclass
class GenerationSettings:
    """Bundles all user-configurable generation settings for a single run."""

    provider: str = PROVIDER_OPENAI
    temperature: float = DEFAULT_TEMPERATURE
    top_p: float = DEFAULT_TOP_P
    max_tokens: int = DEFAULT_MAX_TOKENS
    platform: str = PLATFORMS[0]
    tone: str = TONES[0]
    length: str = LENGTHS[1]
    include_cta: bool = True
    include_emoji: bool = True
    extra_notes: str = field(default="")
