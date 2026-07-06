import uuid
import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.chat_history import InMemoryChatMessageHistory
from chatbot import chat, store
from database import save_session, save_message, get_all_sessions, get_messages, delete_session

# ─── Page Config ──────────────────────────────────────
st.set_page_config(page_title="Coding Mentor Chatbot", page_icon="🤖")

# Restore JSON messages back into LangChain memory store
def load_session_into_store(session_id):
    messages = get_messages(session_id)
    history = InMemoryChatMessageHistory()
    for msg in messages:
        if msg["role"] == "user":
            history.add_message(HumanMessage(content=msg["content"]))
        else:
            history.add_message(AIMessage(content=msg["content"]))
    store[session_id] = history

# ─── Initialize Session State ─────────────────────────
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

# ─── Sidebar ──────────────────────────────────────────
with st.sidebar:
    st.title("💬 Chat History")

    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.rerun()

    st.divider()

    all_sessions = get_all_sessions()
    if all_sessions:
        for session in all_sessions:
            col1, col2 = st.columns([4, 1])
            with col1:
                label = f"{'🟢 ' if session['id'] == st.session_state.session_id else ''}{session['title']}"
                if st.button(label, key=f"load_{session['id']}", use_container_width=True):
                    st.session_state.session_id = session["id"]
                    st.session_state.messages = get_messages(session["id"])
                    load_session_into_store(session["id"])
                    st.rerun()
            with col2:
                if st.button("🗑️", key=f"del_{session['id']}"):
                    delete_session(session["id"])
                    if st.session_state.session_id == session["id"]:
                        st.session_state.session_id = str(uuid.uuid4())
                        st.session_state.messages = []
                    st.rerun()
    else:
        st.caption("No conversations yet.")

# ─── Main Chat Area ───────────────────────────────────
st.title("Coding Mentor Chatbot")
st.caption("Powered by Groq + LangChain")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if user_input := st.chat_input("Ask your coding mentor...", key="main_chat_input"):

    # Save session title from first message
    if len(st.session_state.messages) == 0:
        title = user_input[:40] + ("..." if len(user_input) > 40 else "")
        save_session(st.session_state.session_id, title)

    # Show & save user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    save_message(st.session_state.session_id, "user", user_input)
    with st.chat_message("user"):
        st.markdown(user_input)

    # Get bot response from chatbot.py
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            config = {"configurable": {"session_id": st.session_state.session_id}}
            response = chat.invoke({"input": user_input}, config=config)
            bot_text = response.content
        st.markdown(bot_text)

    # Save bot response
    st.session_state.messages.append({"role": "assistant", "content": bot_text})
    save_message(st.session_state.session_id, "assistant", bot_text)