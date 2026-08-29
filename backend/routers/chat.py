"""
Router para el Asesor IA.
"""
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from backend.core.dependencies import get_current_user
from backend.models.user import User
from backend.services.ai_analyzer import answer_fitness_question

router = APIRouter(prefix="/chat", tags=["IA Chat"])

class ChatMessage(BaseModel):
    message: str

@router.post("")
def send_chat_message(
    payload: ChatMessage,
    current_user: User = Depends(get_current_user),
):
    """Procesa un mensaje del usuario y devuelve una respuesta generada por IA."""
    response = answer_fitness_question(payload.message)
    return {
        "reply": response
    }
