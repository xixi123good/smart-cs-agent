"""对话 API"""
import uuid
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.observability.tracer import traced_process

router = APIRouter(prefix="/api/chat", tags=["对话"])


class ChatRequest(BaseModel):
    message: str
    conversation_id: str = None


@router.post("/send")
async def send_message(
    req: ChatRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    conv_id = req.conversation_id or str(uuid.uuid4())
    result = await traced_process(
        user_message=req.message,
        user_id=str(current_user.id),
        conversation_id=conv_id,
    )
    return {
        "answer": result["answer"],
        "intent": result["intent"],
        "conversation_id": conv_id,
    }