
import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Customer Support AI",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Customer Support Knowledge Bot")
st.caption("Ask questions from your uploaded support documents.")

# Sidebar - Document Upload
with st.sidebar:
    st.header("📄 Upload Documents")

    uploaded_file = st.file_uploader(
        "Upload PDF or TXT",
        type=["pdf", "txt"]
    )

    if st.button("Upload Document"):
        if uploaded_file is not None:
            files = {
                "file": (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    uploaded_file.type
                )
            }

            try:
                response = requests.post(
                    f"{API_URL}/api/upload",
                    files=files,
                    timeout=120
                )

                if response.status_code == 200:
                    st.success("Document uploaded successfully!")
                    st.json(response.json())
                else:
                    st.error(response.text)

            except requests.RequestException as error:
                st.error(f"Upload failed: {error}")
        else:
            st.warning("Please select a file first.")

# Chat Interface
st.header("💬 Chat with your documents")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for index, message in enumerate(st.session_state.messages):

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message.get("sources"):
            with st.expander("📚 Sources"):
                for source in message["sources"]:
                    st.write(
                        f"{source['source']} - Page {source['page']}"
                    )

        # Feedback for assistant responses
        if message["role"] == "assistant" and message.get("question"):

            if message.get("feedback_status"):
                st.success(
                    f"Thank you! Feedback: {message['feedback_status']}"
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

                        except requests.RequestException as error:
                            st.error(f"Feedback failed: {error}")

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

                        except requests.RequestException as error:
                            st.error(f"Feedback failed: {error}")

# Chat input
question = st.chat_input(
    "Ask your customer support question..."
)

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    try:
        response = requests.post(
            f"{API_URL}/api/chat",
            json={"question": question},
            timeout=120
        )

        if response.status_code == 200:

            result = response.json()

            answer = result["answer"]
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
            st.error(response.text)

    except requests.RequestException as error:
        st.error(f"Chat failed: {error}")

# Clear Chat
if st.button("🗑️ Clear Chat"):
    st.session_state.messages = []
    st.rerun()
