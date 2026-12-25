
import streamlit as st
import os

from dotenv import load_dotenv
from urllib.parse import urlparse

from api_client import check_health, send_chat


# Load environment variables
load_dotenv()

API_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000"
)


# Page configuration
st.set_page_config(
    page_title="CYBERNEXA",
    page_icon="🔐",
    layout="centered"
)


# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []


# Header
st.title("🔐 CYBERNEXA")
st.caption("Indian Consumer Rights & Cyber-Safety Assistant")

st.divider()


# Sidebar
with st.sidebar:
    st.header("System Status")

    if check_health(API_URL):
        st.success("Backend Connected")
    else:
        st.error("Backend Disconnected")

    st.caption(f"API: {API_URL}")

    if st.button("Clear Conversation"):
        st.session_state.messages = []
        st.rerun()


# Display previous messages
for index, message in enumerate(st.session_state.messages):

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        # Display trusted sources
        for source_index, source in enumerate(
            message.get("sources", [])
        ):

            title = source.get("title", "Trusted Resource")
            url = source.get("url", "")

            parsed = urlparse(url)

            if parsed.scheme in ("http", "https") and parsed.netloc:
                st.link_button(
                    title,
                    url,
                    key=f"source_{index}_{source_index}"
                )


# Chat input
user_input = st.chat_input(
    "Ask your cybersecurity question..."
)


if user_input:

    # Save previous conversation for API
    history = [
        {
            "role": message["role"],
            "content": message["content"]
        }
        for message in st.session_state.messages
    ]

    history = history[-20:]

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # Get response from FastAPI
    with st.chat_message("assistant"):

        with st.spinner("CYBERNEXA is thinking..."):

            try:
                answer, sources = send_chat(
                    API_URL,
                    user_input,
                    history
                )

                st.markdown(answer)

                # Display trusted sources
                for index, source in enumerate(sources):

                    title = source.get(
                        "title",
                        "Trusted Resource"
                    )

                    url = source.get("url", "")
                    parsed = urlparse(url)

                    if (
                        parsed.scheme in ("http", "https")
                        and parsed.netloc
                    ):
                        st.link_button(
                            title,
                            url,
                            key=f"new_source_{index}_{len(st.session_state.messages)}"
                        )

                # Save assistant response
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

            except Exception as error:
                st.error(str(error))
