
import os
import streamlit as st
import requests

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(
    page_title="Customer Support AI",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Customer Support Assistant")
st.caption(
    "Your friendly AI assistant for natural conversations "
    "and document-based customer support."
)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar
with st.sidebar:
    st.header("📄 Upload Documents")

    st.caption("Upload PDF or TXT support documents.")

    uploaded_file = st.file_uploader(
        "Choose a document",
        type=["pdf", "txt"]
    )

    if st.button("Upload Document", use_container_width=True):

        if uploaded_file is not None:

            files = {
                "file": (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    uploaded_file.type
                )
            }

            try:
                with st.spinner("Uploading and processing document..."):

                    response = requests.post(
                        f"{API_URL}/api/upload",
                        files=files,
                        timeout=120
                    )

                if response.status_code == 200:
                    result = response.json()

                    st.success("Document uploaded successfully!")

                    st.write(
                        f"Filename: {result.get('filename')}"
                    )

                    st.write(
                        f"Chunks stored: {result.get('chunks_stored')}"
                    )

                else:
                    st.error(
                        f"Upload failed: {response.text}"
                    )

            except requests.RequestException:
                st.error(
                    "Could not connect to the backend. "
                    "Please check whether the server is running."
                )

        else:
            st.warning("Please select a document first.")

    st.divider()

    st.header("💬 Chat Settings")

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.caption("Your conversation history is maintained during this session.")


# Display chat history
st.header("💬 Chat")

for index, message in enumerate(st.session_state.messages):

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("sources"):

            with st.expander("📚 Sources"):

                for source in message["sources"]:
                    st.write(
                        f"📄 {source['source']} — Page {source['page']}"
                    )

        # Feedback for assistant messages
        if (
            message["role"] == "assistant"
            and message.get("question")
            and message.get("sources")
        ):

            if message.get("feedback_status"):

                st.success(
                    f"Thank you for your feedback: "
                    f"{message['feedback_status']}"
                )

            else:

                st.caption("Was this answer helpful?")

                col1, col2 = st.columns(2)

                with col1:

                    if st.button(
                        "👍 Helpful",
                        key=f"helpful_{index}"
                    ):

                        try:
                            feedback_response = requests.post(
                                f"{API_URL}/api/feedback",
                                json={
                                    "question": message["question"],
                                    "answer": message["content"],
                                    "feedback": "Helpful"
                                },
                                timeout=30
                            )

                            if feedback_response.status_code == 200:

                                message["feedback_status"] = "Helpful"
                                st.rerun()

                            else:
                                st.error(feedback_response.text)

                        except requests.RequestException:
                            st.error("Feedback submission failed.")

                with col2:

                    if st.button(
                        "👎 Not Helpful",
                        key=f"not_helpful_{index}"
                    ):

                        try:
                            feedback_response = requests.post(
                                f"{API_URL}/api/feedback",
                                json={
                                    "question": message["question"],
                                    "answer": message["content"],
                                    "feedback": "Not Helpful"
                                },
                                timeout=30
                            )

                            if feedback_response.status_code == 200:

                                message["feedback_status"] = "Not Helpful"
                                st.rerun()

                            else:
                                st.error(feedback_response.text)

                        except requests.RequestException:
                            st.error("Feedback submission failed.")


# Chat input
question = st.chat_input(
    "Message your AI assistant..."
)

if question:

    # Save the current user message
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    # Exclude the current question from history.
    # The backend adds it separately to the Groq request.
    conversation_history = [
        {
            "role": message["role"],
            "content": message["content"]
        }
        for message in st.session_state.messages[:-1]
        if message["role"] in ("user", "assistant")
    ][-10:]

    try:

        with st.spinner("Thinking..."):

            response = requests.post(
                f"{API_URL}/api/chat",
                json={
                    "question": question,
                    "history": conversation_history
                },
                timeout=120
            )

        if response.status_code == 200:

            result = response.json()

            answer = result.get(
                "answer",
                "Sorry, I couldn't generate an answer."
            )

            sources = result.get("sources", [])

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "sources": sources,
                "question": question,
                "feedback_status": None
            })

            st.rerun()

        else:

            st.error(
                f"Chat request failed: {response.text}"
            )

    except requests.RequestException:

        st.error(
            "Unable to connect to the AI server. "
            "Please check your backend connection."
        )
