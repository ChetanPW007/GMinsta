from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class CommentModel(BaseModel):
    user_id: str
    username: str
    text: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class PostCreate(BaseModel):
    content: str
    visibility: str = "public"  # public | followers


class PostInDB(BaseModel):
    id: Optional[str] = None
    author_id: str
    content: str
    media: List[dict] = []
    likes: List[str] = []
    comments: List[CommentModel] = []
    visibility: str = "public"
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        arbitrary_types_allowed = True
