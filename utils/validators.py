"""
utils/validators.py

Input validation helpers using Pydantic. Ensures the application never
sends malformed or empty data to the LLM, and surfaces friendly,
human-readable error messages to the Streamlit UI.
"""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, field_validator, ValidationError


class ProductInput(BaseModel):
    """Validated shape of the user's product/campaign input."""

    product_name: str
    description: str
    audience: str
    platform: str
    tone: str
    length: str
    include_cta: bool
    include_emoji: bool
    extra_notes: str = ""

    @field_validator("product_name")
    @classmethod
    def product_name_must_not_be_empty(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("Product name cannot be empty.")
        if len(value.strip()) < 2:
            raise ValueError("Product name is too short.")
        return value.strip()

    @field_validator("description")
    @classmethod
    def description_must_not_be_empty(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("Product description is required.")
        if len(value.strip()) < 10:
            raise ValueError(
                "Product description is too short — please add a bit more detail."
            )
        return value.strip()

    @field_validator("audience")
    @classmethod
    def audience_may_default(cls, value: str) -> str:
        return value.strip() if value and value.strip() else "General audience"


def validate_product_input(
    product_name: str,
    description: str,
    audience: str,
    platform: str,
    tone: str,
    length: str,
    include_cta: bool,
    include_emoji: bool,
    extra_notes: str = "",
) -> tuple[Optional[ProductInput], List[str]]:
    """
    Validate raw form input and return either a validated model or a list
    of friendly error messages.

    Returns:
        (ProductInput | None, list_of_error_strings)
    """
    try:
        validated = ProductInput(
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
        return validated, []
    except ValidationError as exc:
        errors = [err["msg"] for err in exc.errors()]
        return None, errors


def validate_api_key(provider: str, openai_key: str, google_key: str) -> Optional[str]:
    """
    Check that the correct API key is present for the selected provider.

    Returns:
        None if valid, otherwise a friendly error message string.
    """
    if provider == "OpenAI" and not openai_key:
        return (
            "No OpenAI API key found. Please set OPENAI_API_KEY in your .env file."
        )
    if provider == "Google Gemini" and not google_key:
        return (
            "No Google API key found. Please set GOOGLE_API_KEY in your .env file."
        )
    return None
