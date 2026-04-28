from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class MessageCreate(BaseModel):
    conversation_id: str
    type: str = "text"   # text | image | audio
    content: str


class MessageInDB(BaseModel):
    id: Optional[str] = None
    conversation_id: str
    sender_id: str
    type: str = "text"
    content: str
    seen_by: List[str] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        arbitrary_types_allowed = True


class ConversationCreate(BaseModel):
    type: str = "direct"   # direct | group
    participants: List[str]
    group_name: Optional[str] = None
    group_photo: Optional[str] = None


class ConversationInDB(BaseModel):
    id: Optional[str] = None
    type: str
    participants: List[str]
    group_name: Optional[str] = None
    group_photo: Optional[str] = None
    admin: Optional[str] = None
    last_message: Optional[dict] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
