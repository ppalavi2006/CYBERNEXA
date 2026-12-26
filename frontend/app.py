import os
from pathlib import Path

import requests
import streamlit as st
from dotenv import load_dotenv

from api_client import check_health, send_chat

REPO_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(REPO_ROOT / ".env", override=False)
load_dotenv(Path(__file__).resolve().parent / ".env", override=False)

DEFAULT_API_URL = "https://vocalist-grip-squiggly.ngrok-free.dev"
API_BASE_URL = os.getenv("API_BASE_URL", DEFAULT_API_URL).strip().rstrip("/")

st.set_page_config(page_title="CYBERNEXA", page_icon="🔐", layout="wide")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "view_mode" not in st.session_state:
    st.session_state.view_mode = "Single Chat"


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


def _render_sources(sources: list | None) -> None:
    if not sources:
        return
    with st.expander("Sources"):
        for src in sources:
            st.write(src)


def _render_compare(data: dict) -> None:
    columns = st.columns(2)
    titles = {
        "base": "**Base (`Qwen2.5-3B-Instruct`)**",
        "lora": "**Fine-Tuned (`cybernexa-final-adapter-v2`)**",
    }
    for column, key in zip(columns, ("base", "lora")):
        branch = data.get(key) or {}
        with column:
            st.markdown(titles[key])
            if branch.get("reply"):
                st.markdown(branch["reply"])
                _render_sources(branch.get("sources"))
            else:
                st.warning(f"No `{key}` response returned.")


with st.sidebar:
    st.markdown("## System Status")
    if check_health(API_BASE_URL):
        st.success("Backend Connected")
    else:
        st.error("Backend Unreachable")

    st.caption(f"API: {API_BASE_URL}")

    view_mode = st.radio(
        "View Mode",
        options=["Single Chat", "Base vs. Fine-Tuned"],
        key="view_mode",
    )

    provider = st.selectbox(
        "Provider (Single Chat)",
        options=["lora", "base"],
        index=0,
        disabled=(view_mode != "Single Chat"),
    )

    if st.button("Clear Conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

st.title("🔐 CYBERNEXA")
st.caption("Indian Consumer Rights & Cyber-Safety Assistant")
st.divider()

if view_mode == "Base vs. Fine-Tuned":
    st.info("Compare the base model and the fine-tuned adapter on the same prompt.")

for msg in st.session_state.messages:
    role = msg.get("role", "assistant")
    if role == "assistant" and msg.get("mode") == "Base vs. Fine-Tuned":
        _render_compare(msg.get("compare_data") or {})
    else:
        with st.chat_message(role):
            st.markdown(msg.get("content", ""))
            if role == "assistant":
                _render_sources(msg.get("sources"))

placeholder = (
    "Enter a cyber-fraud prompt to compare..."
    if view_mode == "Base vs. Fine-Tuned"
    else "Ask about consumer rights or cyber safety..."
)
prompt = st.chat_input(placeholder)

if prompt:
    history_before = _build_history(st.session_state.messages)
    st.session_state.messages.append(
        {"role": "user", "content": prompt, "mode": view_mode}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    try:
        if view_mode == "Single Chat":
            with st.spinner("Waiting for remote GPU response..."):
                answer, sources = send_chat(
                    api_url=API_BASE_URL,
                    message=prompt,
                    history=history_before,
                    mode=provider,
                )
            st.session_state.messages.append(
                {"role": "assistant", "content": answer,
                 "sources": sources, "mode": "Single Chat"}
            )
        else:
            with st.spinner("Running comparison against backend..."):
                result = _send_compare(prompt, history_before)
            st.session_state.messages.append(
                {"role": "assistant",
                 "content": (result.get("lora") or {}).get("reply", ""),
                 "compare_data": result,
                 "mode": "Base vs. Fine-Tuned"}
            )

        st.rerun()

    except Exception as exc:
        st.error(f"Request failed: {exc}")