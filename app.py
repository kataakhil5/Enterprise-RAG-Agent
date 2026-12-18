
import streamlit as st
import requests
import uuid

# =========================================================
# CUSTOM UI STYLE
# =========================================================

st.markdown(
    """
    <style>

    .main {
        padding-top: 1rem;
    }

    .block-container {
        max-width: 1200px;
        padding-top: 2rem;
    }

    h1 {
        font-size: 2.5rem;
    }

    [data-testid="stSidebar"] {
        border-right: 1px solid rgba(128,128,128,0.2);
    }

    .agent-status {
        padding: 12px;
        border-radius: 10px;
        border: 1px solid rgba(128,128,128,0.3);
        margin-bottom: 10px;
    }

    </style>
    """,
    unsafe_allow_html=True
)
# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Enterprise AI Knowledge Agent",
    page_icon="🤖",
    layout="wide"
)


# =========================================================
# CONFIGURATION
# =========================================================

API_URL = "http://127.0.0.1:8000"


# =========================================================
# SESSION STATE
# =========================================================

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())


if "messages" not in st.session_state:
    st.session_state.messages = []


# =========================================================
# HEADER
# =========================================================

st.title("🤖 Enterprise AI Knowledge Agent")

st.caption(
    "RAG • LangGraph • Calculator • Conversation Memory • Document Upload"
)


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.header("📄 Knowledge Base")

    uploaded_file = st.file_uploader(
        "Upload PDF or TXT",
        type=["pdf", "txt"]
    )

    if uploaded_file is not None:

        if st.button("📤 Upload Document"):

            try:

                with st.spinner(
                    "Uploading and indexing document..."
                ):

                    response = requests.post(
                        f"{API_URL}/upload",
                        files={
                            "file": (
                                uploaded_file.name,
                                uploaded_file.getvalue(),
                                uploaded_file.type
                            )
                        },
                        timeout=120
                    )


                if response.status_code == 200:

                    data = response.json()

                    st.success(
                        "Document uploaded successfully!"
                    )

                    st.write(
                        f"**File:** {data['filename']}"
                    )

                    st.write(
                        f"**Chunks added:** "
                        f"{data['chunks_added']}"
                    )

                else:

                    st.error(
                        f"Upload failed: "
                        f"{response.text}"
                    )

            except requests.exceptions.RequestException as e:

                st.error(
                    f"Could not connect to FastAPI:\n\n{e}"
                )


    st.divider()

    st.header("💬 Conversation")

    if st.button("🗑️ Clear Conversation"):

        try:

            response = requests.post(
                f"{API_URL}/memory/clear",
                json={
                    "session_id":
                        st.session_state.session_id
                },
                timeout=30
            )


            if response.status_code == 200:

                st.session_state.messages = []

                st.session_state.session_id = (
                    str(uuid.uuid4())
                )

                st.success(
                    "Conversation cleared."
                )

                st.rerun()

            else:

                st.error(
                    "Could not clear conversation."
                )

        except requests.exceptions.RequestException as e:

            st.error(
                f"FastAPI connection error:\n\n{e}"
            )


    st.divider()

    st.header("⚙️ Agent")

    st.write(
        f"**Session:** "
        f"`{st.session_state.session_id[:8]}...`"
    )

    st.write(
        "**Backend:** FastAPI"
    )

    st.write(
        "**Agent:** LangGraph"
    )

    st.write(
        "**Vector DB:** ChromaDB"
    )

    st.write(
        "**Memory:** SQLite"
    )


# =========================================================
# DISPLAY CHAT HISTORY
# =========================================================

for message in st.session_state.messages:

    with st.chat_message(
        message["role"]
    ):

        st.markdown(
            message["content"]
        )

        if message["role"] == "assistant":

            if message.get("tool_used"):

                st.caption(
                    f"🔧 Tool: "
                    f"{message['tool_used']}"
                )

            if message.get("sources"):

                with st.expander(
                    "📚 Sources"
                ):

                    for source in message["sources"]:

                        st.write(
                            f"- {source}"
                        )


# =========================================================
# CHAT INPUT
# =========================================================

question = st.chat_input(
    "Ask your AI agent something..."
)


# =========================================================
# SEND QUESTION
# =========================================================

if question:

    # Display user message

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question
        }
    )


    with st.chat_message("user"):

        st.markdown(question)


    # Send to FastAPI

    with st.chat_message("assistant"):

        with st.spinner(
            "Thinking..."
        ):

            try:

                response = requests.post(
                    f"{API_URL}/chat",

                    json={
                        "question": question,
                        "session_id":
                            st.session_state.session_id
                    },

                    timeout=120
                )


                if response.status_code == 200:

                    data = response.json()

                    answer = data.get(
                        "answer",
                        "No answer returned."
                    )

                    tool_used = data.get(
                        "tool_used",
                        "UNKNOWN"
                    )

                    sources = data.get(
                        "sources",
                        []
                    )


                    st.markdown(
                        answer
                    )


                    st.caption(
                        f"🔧 Tool: {tool_used}"
                    )


                    if sources:

                        with st.expander(
                            "📚 Sources"
                        ):

                            for source in sources:

                                st.write(
                                    f"- {source}"
                                )


                    # Save assistant message

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": answer,
                            "tool_used": tool_used,
                            "sources": sources
                        }
                    )


                else:

                    error_message = (
                        f"Backend error "
                        f"{response.status_code}: "
                        f"{response.text}"
                    )

                    st.error(
                        error_message
                    )


            except requests.exceptions.RequestException as e:

                st.error(
                    f"Could not connect to FastAPI:\n\n{e}"
                )
