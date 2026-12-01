
import re
from groq import Groq

from app.config import GROQ_API_KEY, GROQ_MODEL
from app.services.vector_store import vector_store

FALLBACK_MESSAGE = (
    "Sorry, I couldn't find this information in the uploaded "
    "documents. Please upload a relevant support document "
    "or contact customer support."
)

GREETINGS = {
    "hi", "hello", "hey", "good morning",
    "good afternoon", "good evening"
}


def generate_answer(question: str) -> dict:
    question = question.strip()

    if not question:
        return {"answer": "Please enter a question.", "sources": []}

    # Handle simple greetings
    normalized = re.sub(r"[.!?,]+$", "", question.lower()).strip()

    if normalized in GREETINGS:
        return {
            "answer": (
                "Hello! Welcome to AI Customer Support. "
                "How can I help you today?"
            ),
            "sources": []
        }

    # Retrieve relevant document chunks
    matches = vector_store.search(question, top_k=4)

    if not matches:
        return {"answer": FALLBACK_MESSAGE, "sources": []}

    context_parts = []
    sources = []

    for match in matches:
        metadata = match["metadata"]
        source_name = metadata.get("source", "Unknown")
        page_number = metadata.get("page", "N/A")

        context_parts.append(
            f"Source: {source_name}, Page: {page_number}\n"
            f"Content: {match['text']}"
        )

        source_info = {
            "source": source_name,
            "page": page_number
        }

        if source_info not in sources:
            sources.append(source_info)

    context = "\n\n".join(context_parts)

    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY is missing. Please configure your .env file."
        )

    client = Groq(api_key=GROQ_API_KEY)

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a helpful customer support assistant. "
                    "Answer using only the supplied document context. "
                    "Do not invent product details, policies, or solutions. "
                    "If the context does not contain enough information, "
                    "clearly say that the information is not available "
                    "in the uploaded documents. Give clear, simple, "
                    "step-by-step troubleshooting guidance when supported."
                )
            },
            {
                "role": "user",
                "content": (
                    f"DOCUMENT CONTEXT:\n{context}\n\n"
                    f"CUSTOMER QUESTION:\n{question}\n\n"
                    "Answer based only on the document context."
                )
            }
        ],
        temperature=0.2,
        max_tokens=700
    )

    answer = response.choices[0].message.content

    return {
        "answer": answer or FALLBACK_MESSAGE,
        "sources": sources
    }
