
from fastapi import APIRouter, HTTPException

from app.schemas import ChatRequest
from app.services.rag import generate_answer

router = APIRouter(prefix="/api", tags=["Chat"])


@router.post("/chat")
async def chat(request: ChatRequest):

    try:
        if not request.question.strip():
            raise HTTPException(
                status_code=400,
                detail="Please enter a question."
            )

        result = generate_answer(request.question)

        return {
            "success": True,
            "question": request.question,
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Chat processing failed: {str(error)}"
        )
