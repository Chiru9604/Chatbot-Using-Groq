import streamlit as st
import os
from dotenv import load_dotenv
from langchain.chains import ConversationChain
from langchain.chains.conversation.memory import ConversationBufferWindowMemory
from langchain_groq import ChatGroq

load_dotenv()

groq_api_key = os.environ.get('GROQ_API_KEY', '')

st.set_page_config(page_title="Groq Chatbot", page_icon="🗨️", layout="wide")

# Global styles for a modern, appealing look
CUSTOM_STYLE = """
<style>
  /* Background gradient */
  .stApp {
    background: linear-gradient(135deg, #0f172a 0%, #1f2937 50%, #0b1020 100%);
    color: #e5e7eb;
  }
  /* Center content and widen container */
  .block-container {
    padding-top: 1.2rem;
    max-width: 1100px;
  }
  /* Header styling */
  .app-header {
    display: flex; align-items: center; gap: 0.75rem;
    padding: 0.75rem 1rem; border-radius: 12px;
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.1);
    box-shadow: 0 10px 30px rgba(0,0,0,0.25);
    backdrop-filter: blur(6px);
  }
  .app-title { font-size: 1.25rem; font-weight: 600; }
  .app-subtitle { font-size: 0.95rem; opacity: 0.8; }

  /* Chat bubble styling inside chat_message */
  .bubble {
    padding: 0.75rem 1rem; border-radius: 14px;
    border: 1px solid rgba(255,255,255,0.09);
  }
  .bubble-user {
    background: rgba(59,130,246,0.15);
  }
  .bubble-assistant {
    background: rgba(34,197,94,0.15);
  }
  /* Pill tags */
  .pill { display: inline-block; padding: 6px 10px; border-radius: 999px; font-size: 0.8rem; border: 1px solid rgba(255,255,255,0.1); }
  .pill-muted { background: rgba(255,255,255,0.06); }
</style>
"""


def render_header(model: str, mem_k: int, temperature: float):
    st.markdown(CUSTOM_STYLE, unsafe_allow_html=True)
    with st.container():
        st.markdown(
            f"""
            <div class="app-header">
              <div style="font-size:1.35rem">🗨️</div>
              <div>
                <div class="app-title">Groq Chatbot</div>
                <div class="app-subtitle">Fast, friendly, and memory‑aware conversations</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        c1, c2, c3, _ = st.columns([1.2, 1.2, 1.2, 3])
        with c1:
            st.markdown(f"<span class='pill pill-muted'>Model: {model}</span>", unsafe_allow_html=True)
        with c2:
            st.markdown(f"<span class='pill pill-muted'>Memory: {mem_k}</span>", unsafe_allow_html=True)
        with c3:
            st.markdown(f"<span class='pill pill-muted'>Temp: {temperature:.1f}</span>", unsafe_allow_html=True)


def init_state():
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'memory' not in st.session_state:
        st.session_state.memory = None


def sidebar_controls():
    st.sidebar.title("Settings")
    st.sidebar.info(
        "Chat using Groq‑hosted LLMs. This demo may be imperfect."
    )
    model = st.sidebar.selectbox(
        "Model",
        [
            "mixtral-8x7b-32768",
        ],
        index=0,
    )
    mem_k = st.sidebar.slider("Conversational memory length", 1, 10, value=5)
    temperature = st.sidebar.slider("Temperature", 0.0, 1.5, value=0.4, step=0.1)

    clear = st.sidebar.button("Clear chat", type="primary")
    if clear:
        st.session_state.chat_history = []
        st.toast("Chat history cleared")

    return model, mem_k, temperature


def get_llm(model: str, temperature: float):
    return ChatGroq(
        groq_api_key=groq_api_key,
        model_name=model,
        temperature=temperature,
    )


def render_chat():
    for msg in st.session_state.chat_history:
        role = msg["role"]
        content = msg["content"]
        bubble_class = "bubble-user" if role == "user" else "bubble-assistant"
        with st.chat_message(role):
            st.markdown(f"<div class='bubble {bubble_class}'>{content}</div>", unsafe_allow_html=True)


def main():
    init_state()

    model, mem_k, temperature = sidebar_controls()
    render_header(model, mem_k, temperature)

    # Prepare memory and chain
    st.session_state.memory = ConversationBufferWindowMemory(k=mem_k)
    # Rehydrate memory from history
    for m in st.session_state.chat_history:
        if m["role"] == "user":
            # Find the assistant reply that follows; simple pairing
            idx = st.session_state.chat_history.index(m)
            if idx + 1 < len(st.session_state.chat_history) and st.session_state.chat_history[idx + 1]["role"] == "assistant":
                st.session_state.memory.save_context({"input": m["content"]}, {"output": st.session_state.chat_history[idx + 1]["content"]})

    llm = get_llm(model, temperature)
    conversation = ConversationChain(llm=llm, memory=st.session_state.memory, verbose=False)

    render_chat()

    prompt = st.chat_input("Type your message")
    if prompt:
        # Show user message
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(f"<div class='bubble bubble-user'>{prompt}</div>", unsafe_allow_html=True)

        # Get assistant response
        response = conversation(prompt)
        assistant_text = response.get("response", "")
        st.session_state.chat_history.append({"role": "assistant", "content": assistant_text})
        with st.chat_message("assistant"):
            st.markdown(f"<div class='bubble bubble-assistant'>{assistant_text}</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()