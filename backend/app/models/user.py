from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field
from bson import ObjectId


class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema):
        field_schema.update(type="string")


class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    usn: str
    department: str
    year: int = Field(ge=1, le=4)
    bio: Optional[str] = ""
    skills: List[str] = []


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    bio: Optional[str] = None
    skills: Optional[List[str]] = None
    department: Optional[str] = None
    year: Optional[int] = None


class UserInDB(UserBase):
    id: Optional[str] = None
    profile_photo: Optional[str] = None
    cover_photo: Optional[str] = None
    followers: List[str] = []
    following: List[str] = []
    pending_requests: List[str] = []
    is_online: bool = False
    last_seen: Optional[datetime] = None
    is_verified: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class UserPublic(BaseModel):
    id: str
    email: str
    full_name: str
    usn: str
    department: str
    year: int
    bio: Optional[str] = ""
    skills: List[str] = []
    profile_photo: Optional[str] = None
    cover_photo: Optional[str] = None
    followers: List[str] = []
    following: List[str] = []
    is_online: bool = False
    last_seen: Optional[datetime] = None
    created_at: Optional[datetime] = None
