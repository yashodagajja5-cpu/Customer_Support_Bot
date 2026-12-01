
from fastapi import APIRouter, HTTPException

from app.schemas import ChatRequest
from app.services.rag import generate_answer

router = APIRouter(prefix="/api", tags=["Chat"])


@router.post("/chat")
async def chat(request: ChatRequest):

    try:
        question = request.question.strip()

        if not question:
            raise HTTPException(
                status_code=400,
                detail="Please enter a question."
            )

        # Convert conversation history into dictionaries.
        history = [
            message.model_dump()
            for message in request.history
        ]

        # Generate a context-aware response.
        result = generate_answer(
            question=question,
            history=history
        )

        return {
            "success": True,
            "question": question,
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Sorry, I couldn't process your message right now. Please try again."
        )
