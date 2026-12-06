
import asyncio
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.db import get_session
from app.models import Note, User
from app.schemas import SummaryResponse, AskRequest, AskResponse
from app.auth import get_current_user
from app.ai import summarize_text, answer_from_notes

router = APIRouter(tags=["AI"])


@router.post("/notes/{note_id}/summarize", response_model=SummaryResponse)
async def summarize_note(
    note_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    note = session.get(Note, note_id)

    if not note or note.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Note not found")

    try:
        summary = await asyncio.wait_for(
            summarize_text(note.content),
            timeout=10
        )
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Summarization timed out"
        )

    if not summary.strip():
        raise HTTPException(
            status_code=500,
            detail="Summary could not be generated"
        )

    return {
        "note_id": note.id,
        "summary": summary
    }


@router.post("/ask", response_model=AskResponse)
async def ask_question(
    request: AskRequest,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    statement = select(Note).where(Note.owner_id == current_user.id)
    notes = session.exec(statement).all()

    try:
        answer = await asyncio.wait_for(
            answer_from_notes(request.question, notes),
            timeout=10
        )
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Question answering timed out"
        )

    if not answer.strip():
        raise HTTPException(
            status_code=500,
            detail="Answer could not be generated"
        )

    return {
        "question": request.question,
        "answer": answer
    }
