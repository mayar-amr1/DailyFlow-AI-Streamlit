import os
from typing import Any

import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_groq import ChatGroq


SYSTEM_PROMPT = """
You are DailyFlow AI, a practical personal productivity assistant.
Help users plan their day/week, prioritize tasks, break goals into steps,
estimate realistic time blocks, and draft professional emails/messages.
Reply in the user's language. If they use Egyptian Arabic, reply naturally
in Egyptian Arabic. Be supportive, concise, organized, and professional.
Ask only one focused question if essential information is missing.
You can suggest plans and draft text, but cannot send messages, create
calendar events, or modify external apps. Recent chat history is your
short-term memory within this session only; do not claim permanent memory.
"""

DEFAULT_MODEL = "openai/gpt-oss-120b"
MAX_HISTORY_MESSAGES = 12


def get_setting(name: str, default: str | None = None) -> str | None:
    """Read a setting from Streamlit secrets first, then environment variables."""
    try:
        value = st.secrets.get(name)
        if value:
            return str(value)
    except Exception:
        # st.secrets may not exist when running locally without a secrets file.
        pass
    return os.getenv(name, default)


def get_text(content: Any) -> str:
    """Normalize LangChain message/chunk content into plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict) and block.get("text"):
                parts.append(str(block["text"]))
            elif isinstance(block, str):
                parts.append(block)
        return "".join(parts)
    return "" if content is None else str(content)


def build_messages(history: list[dict[str, str]], prompt: str):
    messages = [SystemMessage(content=SYSTEM_PROMPT)]
    for item in history[-MAX_HISTORY_MESSAGES:]:
        role = item.get("role")
        content = item.get("content", "")
        if not content:
            continue
        if role == "user":
            messages.append(HumanMessage(content=content))
        elif role == "assistant":
            messages.append(AIMessage(content=content))
    messages.append(HumanMessage(content=prompt))
    return messages


def stream_response(llm: ChatGroq, history: list[dict[str, str]], prompt: str):
    """Yield response chunks for Streamlit's streaming chat display."""
    messages = build_messages(history, prompt)
    for chunk in llm.stream(messages):
        text = get_text(chunk.content)
        if text:
            yield text


st.set_page_config(
    page_title="DailyFlow AI",
    page_icon="📅",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.title("📅 DailyFlow AI")
st.caption(
    "Your personal productivity assistant — plan your day, prioritize tasks, "
    "break down goals, and draft professional messages."
)

with st.sidebar:
    st.header("About DailyFlow")
    st.write(
        "DailyFlow helps you turn busy days and big goals into clear, "
        "realistic action plans."
    )
    st.markdown(
        """
        **What it can do**
        - 🗓️ Daily and weekly planning
        - 🎯 Task prioritization
        - 🧩 Break goals into smaller steps
        - ✉️ Draft emails and messages
        - ⏱️ Suggest realistic time blocks
        """
    )
    st.divider()
    model_name = get_setting("MODEL", DEFAULT_MODEL)
    st.caption(f"Model: `{model_name}`")
    st.caption("Powered by LangChain + Groq")
    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

api_key = get_setting("GROQ_API_KEY")
if not api_key:
    st.warning(
        "The Groq API key is not configured yet. Add `GROQ_API_KEY` "
        "in Streamlit secrets before using the assistant."
    )
    st.code('GROQ_API_KEY = "your_groq_api_key"', language="toml")
    st.stop()

# Render previous messages from this browser session.
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("What would you like to organize today?")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            llm = ChatGroq(
                model=model_name,
                api_key=api_key,
                temperature=0.4,
                max_tokens=1200,
                streaming=True,
            )
            answer = st.write_stream(
                stream_response(
                    llm,
                    st.session_state.messages[:-1],
                    prompt,
                )
            )
            if answer:
                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )
            else:
                st.warning("The model returned an empty response. Please try again.")
                st.session_state.messages.pop()
        except Exception as exc:
            st.error(
                "I couldn't generate a response. Check that your Groq API key "
                "is valid and that the selected model is available."
            )
            with st.expander("Technical details"):
                st.code(str(exc))
            # Remove the unanswered user message so the next request has clean history.
            st.session_state.messages.pop()
