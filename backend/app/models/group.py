from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class GroupCreate(BaseModel):
    name: str
    description: Optional[str] = ""
    category: str = "general"   # class | club | general


class GroupInDB(BaseModel):
    id: Optional[str] = None
    name: str
    description: Optional[str] = ""
    category: str = "general"
    photo: Optional[str] = None
    admin: str
    members: List[str] = []
    conversation_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
