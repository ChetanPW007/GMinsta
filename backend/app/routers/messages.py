from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from app.database import get_db
from app.middleware.auth import get_current_user
from app.utils.upload import save_upload
from app.socket.events import sio
from bson import ObjectId
from datetime import datetime

router = APIRouter(prefix="/messages", tags=["messages"])


def serialize(doc):
    doc["id"] = str(doc["_id"])
    doc.pop("_id", None)
    return doc


@router.get("/conversations")
async def get_conversations(current_user=Depends(get_current_user)):
    db = get_db()
    convs = await db.conversations.find(
        {"participants": current_user["id"]}
    ).sort("last_message.sent_at", -1).to_list(50)
    result = []
    for c in convs:
        # Enrich DM with the other party's info
        if c.get("type") == "direct":
            other_id = next((p for p in c["participants"] if p != current_user["id"]), None)
            if other_id:
                other = await db.users.find_one({"_id": ObjectId(other_id)})
                if other:
                    c["other_user"] = {
                        "id": str(other["_id"]),
                        "full_name": other["full_name"],
                        "usn": other["usn"],
                        "profile_photo": other.get("profile_photo"),
                        "is_online": other.get("is_online", False),
                    }
        result.append(serialize(c))
    return result


@router.post("/conversations")
async def create_conversation(data: dict, current_user=Depends(get_current_user)):
    db = get_db()
    conv_type = data.get("type", "direct")
    participants = data.get("participants", [])
    if current_user["id"] not in participants:
        participants.append(current_user["id"])

    if conv_type == "direct" and len(participants) == 2:
        existing = await db.conversations.find_one({
            "type": "direct",
            "participants": {"$all": participants, "$size": 2}
        })
        if existing:
            return serialize(existing)

    doc = {
        "type": conv_type,
        "participants": participants,
        "group_name": data.get("group_name"),
        "group_photo": data.get("group_photo"),
        "admin": current_user["id"] if conv_type == "group" else None,
        "last_message": None,
        "created_at": datetime.utcnow(),
    }
    result = await db.conversations.insert_one(doc)
    doc["id"] = str(result.inserted_id)
    doc.pop("_id", None)
    return doc


@router.get("/conversations/{conv_id}/messages")
async def get_messages(conv_id: str, skip: int = 0, limit: int = 50, current_user=Depends(get_current_user)):
    db = get_db()
    msgs = await db.messages.find(
        {"conversation_id": conv_id}
    ).sort("created_at", -1).skip(skip).limit(limit).to_list(limit)
    return [serialize(m) for m in reversed(msgs)]


@router.post("/conversations/{conv_id}/messages")
async def send_message(conv_id: str, data: dict, current_user=Depends(get_current_user)):
    db = get_db()
    msg = {
        "conversation_id": conv_id,
        "sender_id": current_user["id"],
        "type": data.get("type", "text"),
        "content": data.get("content", ""),
        "seen_by": [current_user["id"]],
        "created_at": datetime.utcnow(),
    }
    result = await db.messages.insert_one(msg)
    msg["id"] = str(result.inserted_id)
    msg.pop("_id", None)
    
    # Update last_message on conversation
    await db.conversations.update_one(
        {"_id": ObjectId(conv_id)},
        {"$set": {"last_message": {"text": msg["content"][:80], "sent_at": msg["created_at"]}}}
    )
    
    # Real-time alert
    msg_to_send = {**msg, "created_at": msg["created_at"].isoformat() if isinstance(msg["created_at"], datetime) else msg["created_at"]}
    await sio.emit("new_message_alert", msg_to_send, room=conv_id)
    
    return msg


@router.post("/conversations/{conv_id}/upload")
async def upload_media(conv_id: str, file: UploadFile = File(...), current_user=Depends(get_current_user)):
    content_type = file.content_type or ""
    if "audio" in content_type:
        url = await save_upload(file, "audio")
        msg_type = "audio"
    else:
        url = await save_upload(file, "chat_images")
        msg_type = "image"
        
    db = get_db()
    msg = {
        "conversation_id": conv_id,
        "sender_id": current_user["id"],
        "type": msg_type,
        "content": url,
        "seen_by": [current_user["id"]],
        "created_at": datetime.utcnow(),
    }
    result = await db.messages.insert_one(msg)
    msg["id"] = str(result.inserted_id)
    msg.pop("_id", None)
    
    # Update last_message on conversation
    await db.conversations.update_one(
        {"_id": ObjectId(conv_id)},
        {"$set": {"last_message": {"text": f"[Attachment]", "sent_at": msg["created_at"]}}}
    )
    
    # Real-time alert
    msg_to_send = {**msg, "created_at": msg["created_at"].isoformat() if isinstance(msg["created_at"], datetime) else msg["created_at"]}
    await sio.emit("new_message_alert", msg_to_send, room=conv_id)
    
    return msg


@router.post("/conversations/{conv_id}/seen")
async def mark_seen(conv_id: str, current_user=Depends(get_current_user)):
    db = get_db()
    await db.messages.update_many(
        {"conversation_id": conv_id, "seen_by": {"$nin": [current_user["id"]]}},
        {"$addToSet": {"seen_by": current_user["id"]}}
    )
    return {"status": "ok"}
