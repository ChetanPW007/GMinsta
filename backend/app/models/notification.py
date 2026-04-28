from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class NotificationInDB(BaseModel):
    id: Optional[str] = None
    recipient_id: str
    type: str  # follow_request | like | comment | message | group_invite
    actor_id: str
    reference_id: Optional[str] = None
    message: Optional[str] = None
    is_read: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
