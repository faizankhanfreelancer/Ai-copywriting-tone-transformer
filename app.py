"""
app.py

Main Streamlit entry point for the Automated Copywriting & Tone Transformer.
Wires together the UI, validation, prompt engineering, and LLM service
layers. Run with:

    streamlit run app.py
"""

from __future__ import annotations

from datetime import datetime

import streamlit as st

from config import (
    AI_PROVIDERS,
    APP_ICON,
    APP_SUBTITLE,
    APP_TITLE,
    DEFAULT_MAX_TOKENS,
    DEFAULT_TEMPERATURE,
    DEFAULT_TOP_P,
    GOOGLE_API_KEY,
    LENGTHS,
    MAX_MAX_TOKENS,
    MAX_TEMPERATURE,
    MAX_TOP_P,
    MIN_MAX_TOKENS,
    MIN_TEMPERATURE,
    MIN_TOP_P,
    OPENAI_API_KEY,
    PLATFORMS,
    TONES,
)
from services.generator import (
    GenerationResult,
    LLMServiceError,
    generate_ctas,
    generate_hashtags,
    generate_headlines,
    generate_marketing_copy,
)
from utils.logger import get_logger
from utils.validators import validate_api_key, validate_product_input

logger = get_logger(__name__)


# --------------------------------------------------------------------------- #
# Page configuration + styling
# --------------------------------------------------------------------------- #
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    :root {
        --accent: #6C5CE7;
        --accent-soft: #A29BFE;
        --success: #00B894;
        --danger: #D63031;
        --warning: #FDCB6E;
    }

    .app-hero {
        padding: 1.75rem 2rem;
        border-radius: 18px;
        background: linear-gradient(135deg, #6C5CE7 0%, #8E7CF0 45%, #A29BFE 100%);
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 24px rgba(108, 92, 231, 0.25);
    }
    .app-hero h1 {
        margin: 0 0 0.35rem 0;
        font-size: 1.9rem;
        font-weight: 800;
        color: white;
    }
    .app-hero p {
        margin: 0;
        font-size: 1rem;
        opacity: 0.92;
    }

    .card {
        background: var(--background-color, rgba(255,255,255,0.03));
        border: 1px solid rgba(128,128,128,0.18);
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1.25rem;
    }

    .stat-pill {
        display: inline-block;
        padding: 0.35rem 0.85rem;
        border-radius: 999px;
        background: rgba(108, 92, 231, 0.12);
        color: var(--accent);
        font-weight: 600;
        font-size: 0.85rem;
        margin-right: 0.5rem;
        margin-bottom: 0.5rem;
    }

    .platform-badge {
        display: inline-block;
        padding: 0.2rem 0.7rem;
        border-radius: 8px;
        background: rgba(108, 92, 231, 0.15);
        color: var(--accent-soft);
        font-size: 0.8rem;
        font-weight: 700;
        letter-spacing: 0.03em;
        text-transform: uppercase;
    }

    div[data-testid="stButton"] > button {
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.15s ease;
    }
    div[data-testid="stButton"] > button:hover {
        transform: translateY(-1px);
    }

    .output-box {
        border-radius: 14px;
        border: 1px solid rgba(108, 92, 231, 0.35);
        background: rgba(108, 92, 231, 0.06);
        padding: 1.25rem 1.4rem;
        white-space: pre-wrap;
        line-height: 1.55;
        font-size: 0.98rem;
    }

    .history-item {
        border-left: 3px solid var(--accent);
        padding: 0.4rem 0 0.4rem 0.75rem;
        margin-bottom: 0.6rem;
        font-size: 0.85rem;
        opacity: 0.9;
    }

    footer {visibility: hidden;}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# --------------------------------------------------------------------------- #
# Session state initialization
# --------------------------------------------------------------------------- #
def init_session_state() -> None:
    defaults = {
        "history": [],
        "current_result": None,
        "current_platform": PLATFORMS[0],
        "current_product_name": "",
        "prompt_preview": "",
        "hashtags": [],
        "headlines": [],
        "ctas": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_session_state()


# --------------------------------------------------------------------------- #
# Sidebar — provider + model parameters + theme info
# --------------------------------------------------------------------------- #
with st.sidebar:
    st.markdown("## ⚙️ Generation Settings")

    provider = st.selectbox(
        "AI Provider",
        options=AI_PROVIDERS,
        index=0,
        help="Choose which LLM provider generates your copy.",
    )

    key_status_ok = validate_api_key(provider, OPENAI_API_KEY, GOOGLE_API_KEY) is None
    if key_status_ok:
        st.success("API key detected", icon="✅")
    else:
        st.error("API key missing for this provider", icon="⚠️")

    st.markdown("---")

    temperature = st.slider(
        "Temperature",
        min_value=MIN_TEMPERATURE,
        max_value=MAX_TEMPERATURE,
        value=DEFAULT_TEMPERATURE,
        step=0.05,
        help="Higher values = more creative/random. Lower values = more focused/deterministic.",
    )

    top_p = st.slider(
        "Top P",
        min_value=MIN_TOP_P,
        max_value=MAX_TOP_P,
        value=DEFAULT_TOP_P,
        step=0.05,
        help="Controls nucleus sampling. Lower values narrow word choice diversity.",
    )

    max_tokens = st.slider(
        "Max Tokens",
        min_value=MIN_MAX_TOKENS,
        max_value=MAX_MAX_TOKENS,
        value=DEFAULT_MAX_TOKENS,
        step=50,
        help="Maximum length of the generated response.",
    )

    st.markdown("---")
    with st.expander("🎨 Theme Information", expanded=False):
        st.markdown(
            "This app adapts to your **system light/dark mode** automatically "
            "via Streamlit's native theming. Colors are accent-based so both "
            "themes stay readable.\n\n"
            "**Accent color:** `#6C5CE7`"
        )

    st.markdown("---")
    st.markdown("### 🕓 Recent Generations")
    if st.session_state["history"]:
        for i, item in enumerate(reversed(st.session_state["history"][-5:])):
            st.markdown(
                f"<div class='history-item'><b>{item['product_name']}</b> "
                f"· {item['platform']} · {item['tone']}<br>"
                f"<span style='opacity:0.7'>{item['timestamp']}</span></div>",
                unsafe_allow_html=True,
            )
    else:
        st.caption("No generations yet. Your history will appear here.")


# --------------------------------------------------------------------------- #
# Hero header
# --------------------------------------------------------------------------- #
st.markdown(
    f"""
    <div class="app-hero">
        <h1>{APP_ICON} {APP_TITLE}</h1>
        <p>{APP_SUBTITLE}</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------------------------------- #
# Main input form
# --------------------------------------------------------------------------- #
left_col, right_col = st.columns([1.1, 1], gap="large")

with left_col:
    st.markdown("### 📝 Product Details")
    with st.container(border=True):
        product_name = st.text_input(
            "Product Name",
            placeholder="e.g. Aurora Smart Water Bottle",
            key="product_name_input",
        )
        description = st.text_area(
            "Product Description",
            placeholder="Describe what the product is, what it does, and what makes it special...",
            height=130,
            key="description_input",
        )
        audience = st.text_input(
            "Target Audience",
            placeholder="e.g. Busy professionals who care about hydration and wellness",
            key="audience_input",
        )

        col_a, col_b, col_c = st.columns(3)
        with col_a:
            platform = st.selectbox("Platform", options=PLATFORMS, key="platform_input")
        with col_b:
            tone = st.selectbox("Tone", options=TONES, key="tone_input")
        with col_c:
            length = st.selectbox("Length", options=LENGTHS, index=1, key="length_input")

        col_d, col_e = st.columns(2)
        with col_d:
            include_cta = st.checkbox("Include Call To Action", value=True, key="cta_input")
        with col_e:
            include_emoji = st.checkbox("Include Emojis", value=(platform in ["Instagram", "TikTok", "Facebook"]), key="emoji_input")

        extra_notes = st.text_input(
            "Extra notes (optional)",
            placeholder="Anything else the copy should mention or avoid...",
            key="extra_notes_input",
        )

        st.markdown("&nbsp;", unsafe_allow_html=True)
        btn_col1, btn_col2, btn_col3 = st.columns([1, 1, 1])
        with btn_col1:
            generate_clicked = st.button("✨ Generate", type="primary", use_container_width=True)
        with btn_col2:
            regenerate_clicked = st.button("🔁 Regenerate", use_container_width=True, disabled=st.session_state["current_result"] is None)
        with btn_col3:
            reset_clicked = st.button("🗑️ Reset", use_container_width=True)

    st.markdown("### 🧩 Advanced Tools")
    with st.container(border=True):
        adv_col1, adv_col2, adv_col3 = st.columns(3)
        with adv_col1:
            hashtag_clicked = st.button("# Generate Hashtags", use_container_width=True)
        with adv_col2:
            headline_clicked = st.button("🏷️ Generate Headlines", use_container_width=True)
        with adv_col3:
            cta_gen_clicked = st.button("📣 Generate CTAs", use_container_width=True)

        with st.expander("🔍 Prompt Preview"):
            if st.session_state["prompt_preview"]:
                st.code(st.session_state["prompt_preview"], language="text")
            else:
                st.caption("Generate content once to preview the exact prompt sent to the model.")


# --------------------------------------------------------------------------- #
# Reset handling
# --------------------------------------------------------------------------- #
if reset_clicked:
    st.session_state["current_result"] = None
    st.session_state["prompt_preview"] = ""
    st.session_state["hashtags"] = []
    st.session_state["headlines"] = []
    st.session_state["ctas"] = []
    for key in ["product_name_input", "description_input", "audience_input", "extra_notes_input"]:
        st.session_state[key] = ""
    st.rerun()


# --------------------------------------------------------------------------- #
# Generation handling
# --------------------------------------------------------------------------- #
def run_generation() -> None:
    validated, errors = validate_product_input(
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

    if errors:
        for err in errors:
            st.error(err, icon="⚠️")
        return

    key_error = validate_api_key(provider, OPENAI_API_KEY, GOOGLE_API_KEY)
    if key_error:
        st.error(key_error, icon="🔑")
        return

    with st.spinner(f"Generating your {tone.lower()} {platform} copy..."):
        try:
            result: GenerationResult = generate_marketing_copy(
                product_name=validated.product_name,
                description=validated.description,
                audience=validated.audience,
                platform=platform,
                tone=tone,
                length=length,
                include_cta=include_cta,
                include_emoji=include_emoji,
                provider=provider,
                temperature=temperature,
                top_p=top_p,
                max_tokens=max_tokens,
                extra_notes=extra_notes,
            )
        except LLMServiceError as exc:
            st.error(str(exc), icon="🚫")
            logger.error("Generation failed: %s", exc)
            return

    st.session_state["current_result"] = result
    st.session_state["prompt_preview"] = result.prompt_used
    st.session_state["hashtags"] = []
    st.session_state["headlines"] = []
    st.session_state["ctas"] = []
    st.session_state["history"].append(
        {
            "product_name": validated.product_name,
            "platform": platform,
            "tone": tone,
            "timestamp": datetime.now().strftime("%b %d, %H:%M"),
            "content": result.content,
        }
    )
    st.success(f"Generated in {result.duration_seconds:.1f}s using {result.provider}", icon="✅")


if generate_clicked or regenerate_clicked:
    run_generation()

if hashtag_clicked:
    key_error = validate_api_key(provider, OPENAI_API_KEY, GOOGLE_API_KEY)
    if not product_name.strip():
        st.error("Enter a product name first.", icon="⚠️")
    elif key_error:
        st.error(key_error, icon="🔑")
    else:
        with st.spinner("Generating hashtags..."):
            try:
                st.session_state["hashtags"] = generate_hashtags(
                    product_name, description or product_name, platform, provider, temperature, top_p
                )
            except LLMServiceError as exc:
                st.error(str(exc), icon="🚫")

if headline_clicked:
    key_error = validate_api_key(provider, OPENAI_API_KEY, GOOGLE_API_KEY)
    if not product_name.strip():
        st.error("Enter a product name first.", icon="⚠️")
    elif key_error:
        st.error(key_error, icon="🔑")
    else:
        with st.spinner("Generating headlines..."):
            try:
                st.session_state["headlines"] = generate_headlines(
                    product_name, description or product_name, tone, provider, temperature, top_p
                )
            except LLMServiceError as exc:
                st.error(str(exc), icon="🚫")

if cta_gen_clicked:
    key_error = validate_api_key(provider, OPENAI_API_KEY, GOOGLE_API_KEY)
    if not product_name.strip():
        st.error("Enter a product name first.", icon="⚠️")
    elif key_error:
        st.error(key_error, icon="🔑")
    else:
        with st.spinner("Generating CTAs..."):
            try:
                st.session_state["ctas"] = generate_ctas(
                    product_name, platform, tone, provider, temperature, top_p
                )
            except LLMServiceError as exc:
                st.error(str(exc), icon="🚫")


# --------------------------------------------------------------------------- #
# Output panel
# --------------------------------------------------------------------------- #
with right_col:
    st.markdown("### 🎯 Generated Copy")

    result: GenerationResult | None = st.session_state["current_result"]

    if result is None:
        st.markdown(
            "<div class='card'>Fill in the product details and click "
            "<b>Generate</b> to see your marketing copy appear here.</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"<span class='platform-badge'>{platform}</span>&nbsp;&nbsp;"
            f"<span class='stat-pill'>🔠 {result.stats.character_count} chars</span>"
            f"<span class='stat-pill'>📝 {result.stats.word_count} words</span>"
            f"<span class='stat-pill'>⏱️ {result.stats.reading_time_display}</span>"
            f"<span class='stat-pill'>🤖 {result.model}</span>",
            unsafe_allow_html=True,
        )
        st.markdown(
            f"<div class='output-box'>{result.content}</div>",
            unsafe_allow_html=True,
        )

        st.markdown("&nbsp;", unsafe_allow_html=True)
        out_col1, out_col2 = st.columns(2)
        with out_col1:
            st.download_button(
                "⬇️ Download as TXT",
                data=result.content,
                file_name=f"{product_name or 'marketing_copy'}_{platform}.txt".replace(" ", "_"),
                mime="text/plain",
                use_container_width=True,
            )
        with out_col2:
            md_content = f"# {product_name}\n\n**Platform:** {platform}  \n**Tone:** {tone}\n\n---\n\n{result.content}"
            st.download_button(
                "⬇️ Download as Markdown",
                data=md_content,
                file_name=f"{product_name or 'marketing_copy'}_{platform}.md".replace(" ", "_"),
                mime="text/markdown",
                use_container_width=True,
            )

        st.text_area(
            "📋 Copy from here",
            value=result.content,
            height=120,
            help="Select all (Ctrl/Cmd+A) and copy (Ctrl/Cmd+C).",
            key="copy_output_area",
        )

    # Hashtags / headlines / CTAs panels
    if st.session_state["hashtags"]:
        st.markdown("#### # Hashtag Suggestions")
        st.markdown(
            "<div class='card'>" + " ".join(st.session_state["hashtags"]) + "</div>",
            unsafe_allow_html=True,
        )

    if st.session_state["headlines"]:
        st.markdown("#### 🏷️ Headline Options")
        st.markdown(
            "<div class='card'>"
            + "<br>".join(f"• {h}" for h in st.session_state["headlines"])
            + "</div>",
            unsafe_allow_html=True,
        )

    if st.session_state["ctas"]:
        st.markdown("#### 📣 Call-To-Action Options")
        st.markdown(
            "<div class='card'>"
            + "<br>".join(f"• {c}" for c in st.session_state["ctas"])
            + "</div>",
            unsafe_allow_html=True,
        )

    if len(st.session_state["history"]) > 1:
        with st.expander("📚 Session History (all generations)"):
            for i, item in enumerate(reversed(st.session_state["history"])):
                st.markdown(f"**{item['product_name']}** · {item['platform']} · {item['tone']} · {item['timestamp']}")
                st.markdown(
                    f"<div class='output-box' style='font-size:0.85rem;'>{item['content']}</div>",
                    unsafe_allow_html=True,
                )
                st.markdown("---")


# --------------------------------------------------------------------------- #
# Footer
# --------------------------------------------------------------------------- #
st.markdown("---")
st.caption(
    "Automated Copywriting & Tone Transformer · Built with Streamlit, OpenAI & Google Gemini SDKs"
)
