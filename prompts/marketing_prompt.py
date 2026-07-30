"""
prompts/marketing_prompt.py

All prompt engineering lives here. Prompts are never hardcoded as static
strings sent to the model — they are assembled dynamically from the user's
form inputs plus platform-specific and tone-specific rule sets.
"""

from __future__ import annotations

from typing import Dict


# --------------------------------------------------------------------------- #
# Platform-specific structural rules
# --------------------------------------------------------------------------- #
PLATFORM_RULES: Dict[str, str] = {
    "LinkedIn": (
        "Write in a professional, business-focused voice suitable for LinkedIn. "
        "Open with a strong hook relevant to business value or industry insight. "
        "Do not use hashtags unless they are genuinely relevant (max 3, placed at "
        "the end). Avoid emojis unless the tone explicitly calls for a lighter feel. "
        "Structure with short paragraphs and, if useful, a brief bullet list of "
        "benefits."
    ),
    "Instagram": (
        "Write for Instagram: short, punchy paragraphs (1-2 sentences each), a "
        "visually engaging tone, and relevant emojis woven in naturally. End with "
        "5-10 relevant hashtags on their own line."
    ),
    "Facebook": (
        "Write for Facebook using a warm, conversational, storytelling style. "
        "Open with a relatable moment or question, build toward the product, and "
        "close with a friendly, inviting statement. Keep hashtags minimal (0-2)."
    ),
    "Twitter/X": (
        "Write for Twitter/X. The ENTIRE post, including any hashtags, must fit "
        "within 280 characters. Be extremely concise, punchy, and attention-"
        "grabbing. Use at most 1-2 hashtags only if space allows."
    ),
    "Email": (
        "Write a complete marketing email with this exact structure, clearly "
        "labeled:\n"
        "Subject Line: <compelling subject line>\n"
        "Greeting: <short greeting>\n"
        "Body: <persuasive body copy explaining the product and its value>\n"
        "CTA: <a single clear call to action>\n"
        "Signature: <a brief, friendly sign-off>"
    ),
    "Website": (
        "Write SEO-friendly website copy. Use a clear H1 headline, followed by "
        "short supporting subheadings (H2-style, written as bolded lines), and "
        "bullet points listing key benefits or features. Keep paragraphs short "
        "and scannable."
    ),
    "YouTube": (
        "Write YouTube video copy with this exact structure, clearly labeled:\n"
        "Video Title: <clickable, curiosity-driven title, under 70 characters>\n"
        "Description: <2-3 paragraph video description optimized for search, "
        "explaining what the video/product offers>\n"
        "CTA: <a call to action encouraging likes, subscriptions, or clicks>"
    ),
    "TikTok": (
        "Write TikTok copy with this exact structure, clearly labeled:\n"
        "Hook: <a single scroll-stopping opening line for the first 1-2 seconds "
        "of video or the caption's first line>\n"
        "Caption: <short, casual, high-energy caption>\n"
        "Hashtags: <5-8 trending, relevant hashtags>"
    ),
}


# --------------------------------------------------------------------------- #
# Tone-specific voice rules
# --------------------------------------------------------------------------- #
TONE_RULES: Dict[str, str] = {
    "Professional": "Use polished, business-appropriate language. Be clear, credible, and confident without being stiff.",
    "Friendly": "Use warm, conversational, approachable language, like talking to a friend.",
    "Luxury": "Use elevated, premium, aspirational language. Emphasize exclusivity, craftsmanship, and prestige.",
    "Funny": "Use humor, playful wit, and light exaggeration. Keep it entertaining while still selling the product.",
    "Persuasive": "Use strong sales-focused language, emphasize benefits and urgency, and guide the reader toward action.",
    "Minimal": "Use simple, concise, stripped-down language. Short sentences. No fluff.",
    "Bold": "Use confident, high-energy, assertive language that grabs attention immediately.",
    "Formal": "Use formal, corporate, grammatically precise language appropriate for a professional business audience.",
    "Casual": "Use relaxed, informal, everyday language, as if chatting with a peer.",
    "Confident": "Use assured, decisive language that projects authority and certainty about the product's value.",
}


# --------------------------------------------------------------------------- #
# Length guidance
# --------------------------------------------------------------------------- #
LENGTH_GUIDANCE: Dict[str, str] = {
    "Short": "Keep the total output brief — roughly 40-80 words (except where a "
    "platform's own structure, like Email or YouTube, requires more).",
    "Medium": "Aim for a moderate length — roughly 80-160 words.",
    "Long": "Write a fuller, more detailed piece — roughly 160-300 words, while "
    "staying tightly focused and free of filler.",
}


def build_marketing_prompt(
    product_name: str,
    description: str,
    audience: str,
    platform: str,
    tone: str,
    length: str,
    include_cta: bool,
    include_emoji: bool,
    extra_notes: str = "",
) -> str:
    """
    Dynamically construct the full prompt sent to the LLM based on all
    user-selected inputs. Nothing here is a static, one-size-fits-all
    template — every section is assembled from the current form state.

    Returns:
        A complete prompt string ready to send to the LLM service.
    """
    platform_rule = PLATFORM_RULES.get(platform, "")
    tone_rule = TONE_RULES.get(tone, "")
    length_rule = LENGTH_GUIDANCE.get(length, "")

    cta_instruction = (
        "Include a single, clear call-to-action appropriate for this platform."
        if include_cta
        else "Do not include an explicit call-to-action."
    )
    emoji_instruction = (
        "You may use emojis where they naturally fit the tone and platform."
        if include_emoji
        else "Do not use any emojis."
    )

    extra_section = f"\nAdditional notes from the user:\n{extra_notes.strip()}\n" if extra_notes.strip() else ""

    prompt = f"""You are an expert marketing copywriter with years of experience writing high-converting content for top brands across every major platform.

Create marketing content using the following information.

Product:
{product_name}

Description:
{description}

Audience:
{audience}

Platform:
{platform}

Tone:
{tone}

Length:
{length}

Include CTA:
{include_cta}

Include Emojis:
{include_emoji}
{extra_section}
Platform-specific requirements:
{platform_rule}

Tone requirements:
{tone_rule}

Length requirements:
{length_rule}

Additional instructions:
- {cta_instruction}
- {emoji_instruction}
- Write only the final marketing copy — no preamble, no explanations, no notes about what you're doing.
- Do not repeat these instructions back in your answer.
- Generate engaging marketing copy optimized specifically for {platform}, in a {tone.lower()} tone.
"""
    return prompt.strip()


def build_hashtag_prompt(product_name: str, description: str, platform: str, count: int = 8) -> str:
    """Build a focused prompt for generating standalone hashtags."""
    return (
        f"Generate exactly {count} relevant, non-generic marketing hashtags for "
        f"{platform} for the following product. Return ONLY the hashtags, "
        f"space-separated, each starting with '#', no other text.\n\n"
        f"Product: {product_name}\nDescription: {description}"
    )


def build_headline_prompt(product_name: str, description: str, tone: str, count: int = 5) -> str:
    """Build a focused prompt for generating alternative headlines."""
    return (
        f"Generate exactly {count} short, attention-grabbing headline options "
        f"in a {tone.lower()} tone for the following product. Return ONLY a "
        f"numbered list of headlines, nothing else.\n\n"
        f"Product: {product_name}\nDescription: {description}"
    )


def build_cta_prompt(product_name: str, platform: str, tone: str, count: int = 5) -> str:
    """Build a focused prompt for generating alternative calls-to-action."""
    return (
        f"Generate exactly {count} short call-to-action phrases (3-8 words each) "
        f"in a {tone.lower()} tone, suitable for {platform}, for the following "
        f"product. Return ONLY a numbered list, nothing else.\n\nProduct: {product_name}"
    )
