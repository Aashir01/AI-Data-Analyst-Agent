from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.chat import ChatMessage, ChatSession
from app.models.dataset import Dataset
from app.schemas.chat import ChatMessageCreate, ChatSessionCreate
from app.services import dev_store
from app.services.chat_service import answer_data_question

router = APIRouter()


@router.post("/{dataset_id}/chat/sessions")
def create_session(
    dataset_id: UUID,
    payload: ChatSessionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> dict:
    try:
        dataset = (
            db.query(Dataset)
            .filter(Dataset.id == dataset_id, Dataset.tenant_id == current_user.tenant_id)
            .first()
        )
    except SQLAlchemyError:
        dataset = dev_store.get_dataset(str(dataset_id), str(current_user.tenant_id))
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    if isinstance(dataset, dict):
        session = dev_store.create_chat_session(
            dataset_id=str(dataset_id),
            tenant_id=str(current_user.tenant_id),
            user_id=str(current_user.id),
            title=payload.title,
        )
        return {"session_id": session["id"], "title": session["title"]}

    session = ChatSession(
        tenant_id=current_user.tenant_id,
        dataset_id=dataset_id,
        user_id=current_user.id,
        title=payload.title,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return {"session_id": str(session.id), "title": session.title}


@router.get("/{dataset_id}/chat/sessions")
def list_sessions(dataset_id: UUID, db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> list[dict]:
    try:
        rows = (
            db.query(ChatSession)
            .filter(ChatSession.dataset_id == dataset_id, ChatSession.tenant_id == current_user.tenant_id)
            .order_by(ChatSession.updated_at.desc())
            .all()
        )
        return [{"id": str(r.id), "title": r.title, "updated_at": r.updated_at} for r in rows]
    except SQLAlchemyError:
        rows = dev_store.list_chat_sessions(str(dataset_id), str(current_user.tenant_id))
        return [{"id": r["id"], "title": r["title"], "updated_at": r["updated_at"]} for r in rows]


@router.get("/{dataset_id}/chat/sessions/{session_id}")
def get_session(
    dataset_id: UUID,
    session_id: UUID,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> dict:
    try:
        session = (
            db.query(ChatSession)
            .filter(
                ChatSession.id == session_id,
                ChatSession.dataset_id == dataset_id,
                ChatSession.tenant_id == current_user.tenant_id,
            )
            .first()
        )
    except SQLAlchemyError:
        session = dev_store.get_chat_session(str(session_id), str(dataset_id), str(current_user.tenant_id))
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")

    if isinstance(session, dict):
        messages = dev_store.get_chat_messages(str(session_id))
        return {
            "id": session["id"],
            "title": session["title"],
            "messages": messages,
        }

    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id, ChatMessage.tenant_id == current_user.tenant_id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )
    return {
        "id": str(session.id),
        "title": session.title,
        "messages": [
            {
                "id": str(m.id),
                "role": m.role,
                "content": m.content,
                "result": m.result_json,
                "created_at": m.created_at,
            }
            for m in messages
        ],
    }


@router.post("/{dataset_id}/chat/sessions/{session_id}/messages")
def create_message(
    dataset_id: UUID,
    session_id: UUID,
    payload: ChatMessageCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> dict:
    try:
        session = (
            db.query(ChatSession)
            .filter(
                ChatSession.id == session_id,
                ChatSession.dataset_id == dataset_id,
                ChatSession.tenant_id == current_user.tenant_id,
            )
            .first()
        )
    except SQLAlchemyError:
        session = dev_store.get_chat_session(str(session_id), str(dataset_id), str(current_user.tenant_id))
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")

    try:
        dataset = (
            db.query(Dataset)
            .filter(Dataset.id == dataset_id, Dataset.tenant_id == current_user.tenant_id)
            .first()
        )
    except SQLAlchemyError:
        dataset = dev_store.get_dataset(str(dataset_id), str(current_user.tenant_id))
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    storage_key = dataset.storage_key if hasattr(dataset, "storage_key") else dataset.get("storage_key")
    local_file = Path("uploads") / storage_key.replace("/", "_")
    if not local_file.exists():
        raise HTTPException(status_code=400, detail="Dataset local file missing in dev mode")

    if isinstance(session, dict):
        dev_store.append_chat_message(str(session_id), "user", payload.content)
        answer = answer_data_question(str(local_file), payload.content)
        dev_store.append_chat_message(str(session_id), "assistant", answer["answer"], answer["query_result"])
        return {"answer": answer["answer"], "result": answer["query_result"]}

    user_msg = ChatMessage(
        tenant_id=current_user.tenant_id,
        session_id=session_id,
        role="user",
        content=payload.content,
    )
    db.add(user_msg)

    answer = answer_data_question(str(local_file), payload.content)
    ai_msg = ChatMessage(
        tenant_id=current_user.tenant_id,
        session_id=session_id,
        role="assistant",
        content=answer["answer"],
        query_plan_json={"mode": "safe-query"},
        result_json=answer["query_result"],
    )
    db.add(ai_msg)
    db.commit()

    return {"answer": ai_msg.content, "result": ai_msg.result_json}
