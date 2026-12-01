
import csv
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/api", tags=["Feedback"])

FEEDBACK_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "feedback.csv"
)

FEEDBACK_FILE.parent.mkdir(parents=True, exist_ok=True)


class FeedbackRequest(BaseModel):
    question: str
    answer: str
    feedback: str


@router.post("/feedback")
async def submit_feedback(request: FeedbackRequest):

    if request.feedback not in ["Helpful", "Not Helpful"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid feedback value."
        )

    file_exists = FEEDBACK_FILE.exists()

    with open(
        FEEDBACK_FILE,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "timestamp",
                "question",
                "answer",
                "feedback"
            ])

        writer.writerow([
            datetime.now().isoformat(),
            request.question,
            request.answer,
            request.feedback
        ])

    return {
        "success": True,
        "message": "Thank you for your feedback!",
        "feedback": request.feedback
    }
