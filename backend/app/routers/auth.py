from fastapi import APIRouter, HTTPException, status
import bcrypt
from app.database import get_db
from app.models.user import UserCreate
from app.utils.jwt import create_access_token
from app.utils.email import validate_university_email
from datetime import datetime

router = APIRouter(prefix="/auth", tags=["auth"])

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))



@router.post("/register", status_code=201)
async def register(user_data: UserCreate):
    db = get_db()

    # Validate university email
    if not validate_university_email(user_data.email):
        raise HTTPException(
            status_code=400,
            detail="Only GM University (@gmu.edu) or Gmail (@gmail.com) addresses are allowed."
        )

    # Check duplicates
    existing = await db.users.find_one({
        "$or": [{"email": user_data.email}, {"usn": user_data.usn}]
    })
    if existing:
        raise HTTPException(status_code=409, detail="Email or USN already registered")

    hashed = hash_password(user_data.password)
    doc = {
        "email": user_data.email,
        "full_name": user_data.full_name,
        "usn": user_data.usn,
        "password_hash": hashed,
        "department": user_data.department,
        "year": user_data.year,
        "bio": user_data.bio or "",
        "skills": user_data.skills or [],
        "profile_photo": None,
        "cover_photo": None,
        "followers": [],
        "following": [],
        "pending_requests": [],
        "is_online": False,
        "last_seen": datetime.utcnow(),
        "is_verified": False,
        "created_at": datetime.utcnow(),
    }
    result = await db.users.insert_one(doc)
    token = create_access_token({"sub": str(result.inserted_id)})
    return {"access_token": token, "token_type": "bearer", "user_id": str(result.inserted_id)}


@router.post("/login")
async def login(data: dict):
    db = get_db()
    email = data.get("email", "")
    password = data.get("password", "")

    user = await db.users.find_one({"email": email})
    if not user or not verify_password(password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"sub": str(user["_id"])})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": str(user["_id"]),
    }
