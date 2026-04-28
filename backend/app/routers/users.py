from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import UserUpdate
from app.utils.upload import save_upload
from app.socket.events import sio
from bson import ObjectId

router = APIRouter(prefix="/users", tags=["users"])


def serialize_user(user: dict) -> dict:
    user["id"] = str(user["_id"])
    user.pop("_id", None)
    user.pop("password_hash", None)
    return user


@router.get("/me")
async def get_me(current_user=Depends(get_current_user)):
    return serialize_user(current_user)


@router.get("/search")
async def search_users(q: str, current_user=Depends(get_current_user)):
    db = get_db()
    regex = {"$regex": q, "$options": "i"}
    users = await db.users.find(
        {"$or": [{"full_name": regex}, {"usn": regex}, {"department": regex}]}
    ).limit(20).to_list(20)
    return [serialize_user(u) for u in users]


@router.get("/{user_id}")
async def get_user(user_id: str, current_user=Depends(get_current_user)):
    db = get_db()
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return serialize_user(user)


@router.patch("/me")
async def update_profile(data: UserUpdate, current_user=Depends(get_current_user)):
    db = get_db()
    update = {k: v for k, v in data.dict().items() if v is not None}
    if not update:
        raise HTTPException(status_code=400, detail="No fields to update")
    await db.users.update_one({"_id": ObjectId(current_user["id"])}, {"$set": update})
    updated = await db.users.find_one({"_id": ObjectId(current_user["id"])})
    return serialize_user(updated)


@router.post("/me/photo")
async def upload_photo(file: UploadFile = File(...), current_user=Depends(get_current_user)):
    db = get_db()
    url = await save_upload(file, "avatars")
    await db.users.update_one({"_id": ObjectId(current_user["id"])}, {"$set": {"profile_photo": url}})
    return {"profile_photo": url}


@router.post("/me/cover")
async def upload_cover(file: UploadFile = File(...), current_user=Depends(get_current_user)):
    db = get_db()
    url = await save_upload(file, "covers")
    await db.users.update_one({"_id": ObjectId(current_user["id"])}, {"$set": {"cover_photo": url}})
    return {"cover_photo": url}


@router.post("/{user_id}/request")
async def send_friend_request(user_id: str, current_user=Depends(get_current_user)):
    db = get_db()
    me_id = current_user["id"]
    if me_id == user_id:
        raise HTTPException(status_code=400, detail="Cannot connect with yourself")

    target = await db.users.find_one({"_id": ObjectId(user_id)})
    if not target:
        raise HTTPException(status_code=404, detail="User not found")

    # If already connected, unfollow/disconnect
    if me_id in target.get("followers", []):
        await db.users.update_one({"_id": ObjectId(user_id)}, {"$pull": {"followers": me_id}})
        await db.users.update_one({"_id": ObjectId(me_id)}, {"$pull": {"following": user_id}})
        return {"status": "disconnected"}

    # Check if already requested
    if me_id in target.get("pending_requests", []):
        return {"status": "already_requested"}

    # Add to pending requests
    await db.users.update_one({"_id": ObjectId(user_id)}, {"$addToSet": {"pending_requests": me_id}})
    
    # Create notification
    notif = {
        "recipient_id": user_id,
        "type": "follow_request",
        "actor_id": me_id,
        "reference_id": None,
        "message": f"{current_user['full_name']} sent you a connection request",
        "is_read": False,
        "created_at": __import__("datetime").datetime.utcnow(),
    }
    await db.notifications.insert_one(notif)
    
    # Real-time alert
    await sio.emit("notification_alert", {"type": "follow_request", "message": notif["message"]}, room=f"user_{user_id}")
    
    return {"status": "requested"}


@router.post("/{user_id}/accept")
async def accept_request(user_id: str, current_user=Depends(get_current_user)):
    db = get_db()
    me_id = current_user["id"]
    
    # Check if request exists
    if user_id not in current_user.get("pending_requests", []):
        raise HTTPException(status_code=400, detail="No pending request from this user")

    # Add to followers/following (Mutual for university network)
    await db.users.update_one({"_id": ObjectId(me_id)}, {"$addToSet": {"followers": user_id}, "$pull": {"pending_requests": user_id}})
    await db.users.update_one({"_id": ObjectId(user_id)}, {"$addToSet": {"following": me_id}})
    await db.users.update_one({"_id": ObjectId(user_id)}, {"$addToSet": {"followers": me_id}})
    await db.users.update_one({"_id": ObjectId(me_id)}, {"$addToSet": {"following": user_id}})

    # Notify target
    msg = f"{current_user['full_name']} accepted your connection request"
    await db.notifications.insert_one({
        "recipient_id": user_id,
        "type": "follow_accept",
        "actor_id": me_id,
        "reference_id": None,
        "message": msg,
        "is_read": False,
        "created_at": __import__("datetime").datetime.utcnow(),
    })
    
    # Real-time alert
    await sio.emit("notification_alert", {"type": "follow_accept", "message": msg}, room=f"user_{user_id}")
    
    return {"status": "connected"}


@router.post("/{user_id}/decline")
async def decline_request(user_id: str, current_user=Depends(get_current_user)):
    db = get_db()
    me_id = current_user["id"]
    await db.users.update_one({"_id": ObjectId(me_id)}, {"$pull": {"pending_requests": user_id}})
    return {"status": "declined"}


@router.get("/me/pending")
async def get_pending_requests(current_user=Depends(get_current_user)):
    db = get_db()
    request_ids = [ObjectId(rid) for rid in current_user.get("pending_requests", [])]
    requesters = await db.users.find({"_id": {"$in": request_ids}}).to_list(100)
    return [serialize_user(r) for r in requesters]


@router.get("/{user_id}/followers")
async def get_followers(user_id: str, current_user=Depends(get_current_user)):
    db = get_db()
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    follower_ids = [ObjectId(fid) for fid in user.get("followers", [])]
    followers = await db.users.find({"_id": {"$in": follower_ids}}).to_list(100)
    return [serialize_user(f) for f in followers]


@router.get("/{user_id}/following")
async def get_following(user_id: str, current_user=Depends(get_current_user)):
    db = get_db()
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    following_ids = [ObjectId(fid) for fid in user.get("following", [])]
    following = await db.users.find({"_id": {"$in": following_ids}}).to_list(100)
    return [serialize_user(f) for f in following]
