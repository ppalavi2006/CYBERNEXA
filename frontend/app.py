import os
import html
from pathlib import Path

import requests
import streamlit as st
from dotenv import load_dotenv

from api_client import check_health, send_chat

# -------------------------------------------------------------------
# Configuration — keep the existing backend connection unchanged.
# -------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(REPO_ROOT / ".env", override=False)
load_dotenv(Path(__file__).resolve().parent / ".env", override=False)

DEFAULT_API_URL = "https://vocalist-grip-squiggly.ngrok-free.dev"
API_BASE_URL = os.getenv("API_BASE_URL", DEFAULT_API_URL).strip().rstrip("/")

st.set_page_config(
    page_title="CYBERNEXA | Cyber Safety Assistant",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------------------------------------------------------
# Session state — retain the existing conversation and mode behavior.
# -------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "view_mode" not in st.session_state:
    st.session_state.view_mode = "Single Chat"
if "app_theme" not in st.session_state:
    st.session_state.app_theme = "Light"


def _build_history(messages: list[dict]) -> list[dict]:
    return [
        {"role": m["role"], "content": m["content"]}
        for m in messages
        if m.get("role") in ("user", "assistant") and m.get("content")
    ]


def _send_compare(message: str, history: list[dict]) -> dict:
    response = requests.post(
        f"{API_BASE_URL}/compare",
        json={"message": message, "history": history},
        headers={"ngrok-skip-browser-warning": "true"},
        timeout=300,
    )
    if not response.ok:
        raise RuntimeError(f"{response.status_code}: {response.text[:500]}")
    return response.json()


def _render_user_message(content: str) -> None:
    # Render user prompts explicitly so they remain readable in both
    # light and dark Streamlit themes.
    safe_content = html.escape(content).replace("\\n", "<br>")
    st.markdown(
        f'<div class="user-prompt"><div class="user-prompt-label">YOU</div>'
        f'<div class="user-prompt-text">{safe_content}</div></div>',
        unsafe_allow_html=True,
    )


def _render_sources(sources: list | None) -> None:
    if not sources:
        return
    with st.expander("↗  Official sources and references"):
        for src in sources:
            if isinstance(src, dict):
                title = src.get("title") or src.get("name") or "Reference"
                url = src.get("url") or src.get("link")
                if url:
                    st.markdown(f"- [{title}]({url})")
                else:
                    st.write(src)
            else:
                st.write(src)


def _render_compare(data: dict) -> None:
    columns = st.columns(2, gap="large")
    model_details = [
        ("base", "Base model", "Qwen2.5-3B-Instruct", "BASE"),
        ("lora", "Fine-tuned model", "cybernexa-final-adapter-v2", "CYBERNEXA"),
    ]

    for column, (key, heading, model_name, tag) in zip(columns, model_details):
        branch = data.get(key) or {}
        with column:
            with st.container(border=True):
                st.markdown(
                    f"""
                    <div class="model-heading">
                      <div>
                        <div class="model-title">{heading}</div>
                        <div class="model-name">{model_name}</div>
                      </div>
                      <span class="model-tag">{tag}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.markdown("---")
                if branch.get("reply"):
                    st.markdown(branch["reply"])
                    _render_sources(branch.get("sources"))
                else:
                    st.warning(f"No {heading.lower()} response was returned.")


# -------------------------------------------------------------------
# Visual theme — presentation only; API and conversation behavior unchanged.
# -------------------------------------------------------------------
with st.sidebar:
    st.radio(
        "Appearance",
        options=["Light", "Dark"],
        horizontal=True,
        key="app_theme",
        help="Change the app colors. This only affects the interface.",
    )

if st.session_state.app_theme == "Dark":
    palette = {
        "page": "#111318", "surface": "#1a1d25", "surface_alt": "#222633",
        "ink": "#edf0f7", "muted": "#a5adbd", "accent": "#b69af5",
        "accent_dark": "#c8b5ff", "border": "#343a49", "soft": "#29243a",
        "header": "rgba(17, 19, 24, .9)", "shadow": "rgba(0, 0, 0, .22)",
        "user_bg": "linear-gradient(110deg, #29243a, #242331)",
        "user_border": "#494064", "tag_bg": "#302945", "tag_border": "#51436f",
        "success_bg": "#183329", "success_ink": "#b8ebd0",
        "success_border": "#285b43", "button_bg": "#302945",
        "button_hover": "#40345d", "input_bg": "#1a1d25",
    }
else:
    palette = {
        "page": "#f7f5fb", "surface": "#ffffff", "surface_alt": "#fbfaff",
        "ink": "#292438", "muted": "#777184", "accent": "#8961d5",
        "accent_dark": "#7048bf", "border": "#e9e3f1", "soft": "#f1ebfb",
        "header": "rgba(247, 245, 251, .86)", "shadow": "rgba(48, 36, 72, .05)",
        "user_bg": "linear-gradient(110deg, #f0eafd, #fbf8ff)",
        "user_border": "#e2d7f4", "tag_bg": "#f1ebfb", "tag_border": "#e6dcf7",
        "success_bg": "#f0faf5", "success_ink": "#245b43",
        "success_border": "#ccebd9", "button_bg": "#f6f1fd",
        "button_hover": "#eee6fb", "input_bg": "#ffffff",
    }

st.markdown(
    f"""
    <style>
    :root {{
        --page: {palette["page"]};
        --surface: {palette["surface"]};
        --surface-alt: {palette["surface_alt"]};
        --ink: {palette["ink"]};
        --muted: {palette["muted"]};
        --accent: {palette["accent"]};
        --accent-dark: {palette["accent_dark"]};
        --border: {palette["border"]};
        --soft: {palette["soft"]};
        --shadow: {palette["shadow"]};
    }}
    .stApp {{
        background:
          radial-gradient(ellipse at 12% 0%, rgba(137, 97, 213, .12), transparent 36%),
          radial-gradient(ellipse at 92% 12%, rgba(210, 120, 180, .08), transparent 30%),
          var(--page);
        color: var(--ink);
    }}
    [data-testid="stHeader"] {{ background: {palette["header"]}; }}
    .block-container {{ max-width: 1320px; padding-top: 2rem; padding-bottom: 5rem; }}
    [data-testid="stSidebar"] {{
        background: var(--surface);
        border-right: 1px solid var(--border);
    }}
    [data-testid="stSidebar"] .block-container {{ padding-top: 1.6rem; }}
    h1, h2, h3, h4, p, label, .stMarkdown, [data-testid="stWidgetLabel"] {{
        color: var(--ink);
    }}
    .brand-row {{ display:flex; align-items:center; gap:12px; margin-bottom:1.5rem; }}
    .brand-mark {{
        display:flex; align-items:center; justify-content:center;
        width:44px; height:44px; border-radius:15px; color:white;
        font-size:23px; background:linear-gradient(140deg,#a889ed,#7952c8);
        box-shadow:0 7px 18px rgba(137,97,213,.22);
    }}
    .brand-name {{ font-size:1.25rem; line-height:1.2; font-weight:750; letter-spacing:-.4px; color:var(--ink); }}
    .brand-subtitle {{ color:var(--muted); font-size:.78rem; margin-top:3px; }}
    .hero {{ text-align:center; padding:1.5rem 1rem 1.15rem; margin:.1rem auto 1.1rem; max-width:850px; }}
    .hero-icon {{ font-size:2rem; margin-bottom:.25rem; }}
    .hero h1 {{ font-size:clamp(1.8rem,3vw,2.55rem); font-weight:750; letter-spacing:-1.2px; margin:0; color:var(--ink); }}
    .hero p {{ color:var(--muted); font-size:1rem; margin-top:.55rem; }}
    .section-kicker {{ color:var(--accent-dark); font-size:.75rem; font-weight:750; letter-spacing:1.1px; text-transform:uppercase; margin:.4rem 0 .45rem; }}
    .model-heading {{ display:flex; align-items:center; justify-content:space-between; gap:10px; min-height:48px; }}
    .model-title {{ color:var(--ink); font-size:1.03rem; font-weight:750; }}
    .model-name {{ color:var(--muted); font-size:.76rem; margin-top:4px; overflow-wrap:anywhere; }}
    .model-tag {{ color:var(--accent-dark); background:{palette["tag_bg"]}; border:1px solid {palette["tag_border"]}; border-radius:999px; padding:5px 10px; font-size:.65rem; font-weight:750; letter-spacing:.6px; white-space:nowrap; }}
    [data-testid="stChatMessage"] {{
        background:var(--surface); border:1px solid var(--border); border-radius:18px;
        padding:1rem 1.1rem; box-shadow:0 5px 18px var(--shadow);
    }}
    [data-testid="stChatInput"] {{
        background:{palette["input_bg"]}!important; border:1px solid var(--border)!important;
        border-radius:18px; box-shadow:0 8px 28px var(--shadow);
    }}
    [data-testid="stChatInput"] > div, [data-testid="stChatInput"] textarea {{
        background:{palette["input_bg"]}!important; color:var(--ink)!important;
        -webkit-text-fill-color:var(--ink)!important; caret-color:var(--accent);
    }}
    [data-testid="stChatInput"] textarea::placeholder {{
        color:var(--muted)!important; -webkit-text-fill-color:var(--muted)!important; opacity:1;
    }}
    .stButton > button, .stDownloadButton > button {{
        border-radius:12px; border:1px solid var(--border); color:var(--accent-dark);
        background:{palette["button_bg"]}; font-weight:650;
    }}
    .stButton > button:hover {{ border-color:var(--accent); color:var(--accent-dark); background:{palette["button_hover"]}; }}
    [data-testid="stExpander"] {{
        background:var(--surface); border:1px solid var(--border); border-radius:12px; color:var(--ink);
    }}
    [data-testid="stExpander"] details, [data-testid="stExpander"] summary {{
        background:var(--surface); color:var(--ink); border-color:var(--border);
    }}
    [data-testid="stExpander"] summary p, [data-testid="stExpander"] summary span {{ color:var(--ink); }}
    [data-testid="stExpander"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stExpander"] li {{ color:var(--ink); }}
    [data-testid="stAlert"] {{
        background:{palette["success_bg"]}!important; color:{palette["success_ink"]}!important;
        border:1px solid {palette["success_border"]}!important; border-radius:12px!important;
    }}
    [data-testid="stAlert"] p, [data-testid="stAlert"] span, [data-testid="stAlert"] div {{
        color:{palette["success_ink"]}!important;
    }}
    [data-baseweb="select"] > div, [data-baseweb="select"] input {{
        background:var(--surface)!important; color:var(--ink)!important; border-color:var(--border)!important;
    }}
    [data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"], [role="option"] {{
        background:var(--surface)!important; color:var(--ink)!important;
    }}
    [role="option"]:hover, [role="option"][aria-selected="true"] {{ background:var(--soft)!important; color:var(--ink)!important; }}
    [data-testid="stBottom"], [data-testid="stBottom"] > div {{ background:var(--page)!important; }}
    .user-prompt {{
        background:{palette["user_bg"]}; border:1px solid {palette["user_border"]};
        border-radius:18px; padding:1rem 1.15rem; margin:.65rem 0 1.2rem;
        box-shadow:0 5px 18px var(--shadow);
    }}
    .user-prompt-label {{ color:var(--accent-dark); font-size:.68rem; font-weight:800; letter-spacing:1px; margin-bottom:.4rem; }}
    .user-prompt-text {{ color:var(--ink)!important; font-size:1rem; line-height:1.65; white-space:normal; overflow-wrap:anywhere; }}
    .help-card {{ border:1px solid var(--border); background:var(--surface-alt); border-radius:13px; padding:11px 12px; margin:7px 0; }}
    .help-number {{ color:var(--accent-dark); font-weight:800; font-size:1.2rem; line-height:1.35; }}
    .help-label {{ color:var(--muted); font-size:.76rem; line-height:1.4; }}
    .resource-grid {{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:12px; margin:.7rem 0 1rem; }}
    .resource-card {{ background:var(--surface); border:1px solid var(--border); border-radius:14px; padding:14px; min-height:112px; }}
    .resource-card strong {{ display:block; color:var(--ink); margin-bottom:5px; }}
    .resource-card span {{ display:block; color:var(--muted); font-size:.82rem; line-height:1.45; }}
    .resource-card a {{ color:var(--accent-dark)!important; font-weight:650; text-decoration:none; }}
    hr {{ border-color:var(--border); }}
    @media(max-width:760px) {{
        .resource-grid {{ grid-template-columns:1fr; }}
        .block-container {{ padding-left:1rem; padding-right:1rem; }}
        .hero {{ padding-top:.6rem; }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# -------------------------------------------------------------------
# Sidebar — connection status, mode selection and conversation control.
# -------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div class="brand-row">
          <div class="brand-mark">✦</div>
          <div>
            <div class="brand-name">CYBERNEXA</div>
            <div class="brand-subtitle">Consumer rights & cyber safety</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### Workspace")
    view_mode = st.radio(
        "Chat mode",
        options=["Single Chat", "Base vs. Fine-Tuned"],
        key="view_mode",
        help="Choose one model or compare both models using the same prompt.",
    )

    provider = st.selectbox(
        "Model for single chat",
        options=["lora", "base"],
        index=0,
        format_func=lambda value: (
            "Fine-Tuned model" if value == "lora" else "Base model"
        ),
        disabled=(view_mode != "Single Chat"),
    )

    st.divider()
    st.markdown("#### Connection")
    if check_health(API_BASE_URL):
        st.success("Backend connected", icon="🟢")
    else:
        st.error("Backend unreachable", icon="🔴")

    with st.expander("Connection details"):
        st.caption(f"API endpoint: {API_BASE_URL}")

    st.divider()
    st.markdown("#### Need urgent help?")
    st.markdown(
        """
        <div class="help-card">
          <div class="help-number">1930</div>
          <div class="help-label">Financial cyber fraud helpline</div>
        </div>
        <div class="help-card">
          <div class="help-number">1915</div>
          <div class="help-label">National Consumer Helpline · 8 AM–8 PM, except national holidays</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption("Never share OTPs, UPI PINs, passwords or CVVs.")
    st.markdown(
        "[Report cybercrime ↗](https://cybercrime.gov.in)  ·  "
        "[Consumer complaints ↗](https://consumerhelpline.gov.in)"
    )

    st.divider()
    if st.button("＋  New conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.caption("Your conversation is kept in this session.")

# -------------------------------------------------------------------
# Main header and mode description.
# -------------------------------------------------------------------
st.markdown(
    """
    <div class="hero">
      <div class="hero-icon">✦</div>
      <h1>How can we help you today?</h1>
      <p>Clear, practical guidance for cyber scams, online fraud and consumer rights in India.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.expander("Know your consumer rights", expanded=False):
    st.markdown(
        """
        - **Right to Safety:** Protection from goods and services that may be hazardous.
        - **Right to Information:** Clear information about quality, quantity, price and terms.
        - **Right to Choose:** Access to a variety of goods and services at competitive prices.
        - **Right to Be Heard:** Your concerns should receive due consideration.
        - **Right to Seek Redressal:** Seek remedies for unfair trade practices and defective goods or services.
        - **Right to Consumer Education:** Learn about your rights and how to exercise them.
        """
    )
    st.caption("General awareness information. The applicable remedy depends on the facts and the relevant law.")

st.markdown("#### Official help & reporting")
st.markdown(
    """
    <div class="resource-grid">
      <div class="resource-card">
        <strong>Cyber fraud</strong>
        <span>Report cybercrime and financial fraud through the Government of India's portal.</span>
        <a href="https://cybercrime.gov.in" target="_blank">cybercrime.gov.in ↗</a>
      </div>
      <div class="resource-card">
        <strong>Consumer complaints</strong>
        <span>Register grievances about defective products, poor service or unfair practices.</span>
        <a href="https://consumerhelpline.gov.in" target="_blank">National Consumer Helpline ↗</a>
      </div>
      <div class="resource-card">
        <strong>Know your rights</strong>
        <span>Read official consumer awareness and complaint guidance.</span>
        <a href="https://consumerhelpline.gov.in/public/about" target="_blank">About NCH ↗</a>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if view_mode == "Base vs. Fine-Tuned":
    st.markdown('<div class="section-kicker">Model comparison</div>', unsafe_allow_html=True)
    st.caption("Send one question and review both model responses side by side.")
else:
    selected_label = "Fine-Tuned model" if provider == "lora" else "Base model"
    st.caption(f"Currently chatting with: **{selected_label}**")

# -------------------------------------------------------------------
# Previous messages.
# -------------------------------------------------------------------
for msg in st.session_state.messages:
    role = msg.get("role", "assistant")
    if role == "assistant" and msg.get("mode") == "Base vs. Fine-Tuned":
        _render_compare(msg.get("compare_data") or {})
    elif role == "user":
        _render_user_message(msg.get("content", ""))
    else:
        with st.chat_message("assistant"):
            st.markdown(msg.get("content", ""))
            _render_sources(msg.get("sources"))

# -------------------------------------------------------------------
# Input and inference — existing API calls and payloads are preserved.
# -------------------------------------------------------------------
placeholder = (
    "Describe the situation you want both models to answer..."
    if view_mode == "Base vs. Fine-Tuned"
    else "Ask about a cyber scam, online fraud or consumer complaint..."
)
prompt = st.chat_input(placeholder)

if prompt:
    history_before = _build_history(st.session_state.messages)
    st.session_state.messages.append(
        {"role": "user", "content": prompt, "mode": view_mode}
    )

    _render_user_message(prompt)

    try:
        if view_mode == "Single Chat":
            with st.spinner("Preparing your response..."):
                answer, sources = send_chat(
                    api_url=API_BASE_URL,
                    message=prompt,
                    history=history_before,
                    mode=provider,
                )
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": answer,
                    "sources": sources,
                    "mode": "Single Chat",
                }
            )
        else:
            with st.spinner("Comparing both models..."):
                result = _send_compare(prompt, history_before)
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": (result.get("lora") or {}).get("reply", ""),
                    "compare_data": result,
                    "mode": "Base vs. Fine-Tuned",
                }
            )

        st.rerun()

    except Exception as exc:
        st.error(f"Request failed: {exc}")
