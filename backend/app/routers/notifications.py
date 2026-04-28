from fastapi import APIRouter, Depends
from app.database import get_db
from app.middleware.auth import get_current_user
from bson import ObjectId

router = APIRouter(prefix="/notifications", tags=["notifications"])


def serialize(doc):
    doc["id"] = str(doc["_id"])
    doc.pop("_id", None)
    return doc


@router.get("/")
async def get_notifications(skip: int = 0, limit: int = 30, current_user=Depends(get_current_user)):
    db = get_db()
    notifs = await db.notifications.find(
        {"recipient_id": current_user["id"]}
    ).sort("created_at", -1).skip(skip).limit(limit).to_list(limit)

    result = []
    for n in notifs:
        actor = await db.users.find_one({"_id": ObjectId(n["actor_id"])})
        n["actor"] = {
            "id": str(actor["_id"]),
            "full_name": actor["full_name"],
            "usn": actor["usn"],
            "profile_photo": actor.get("profile_photo"),
        } if actor else None
        result.append(serialize(n))
    return result


@router.get("/unread-count")
async def unread_count(current_user=Depends(get_current_user)):
    db = get_db()
    count = await db.notifications.count_documents(
        {"recipient_id": current_user["id"], "is_read": False}
    )
    return {"count": count}


@router.post("/mark-read")
async def mark_all_read(current_user=Depends(get_current_user)):
    db = get_db()
    await db.notifications.update_many(
        {"recipient_id": current_user["id"], "is_read": False},
        {"$set": {"is_read": True}}
    )
    return {"status": "ok"}


@router.delete("/{notif_id}")
async def delete_notification(notif_id: str, current_user=Depends(get_current_user)):
    db = get_db()
    await db.notifications.delete_one({"_id": ObjectId(notif_id), "recipient_id": current_user["id"]})
    return {"status": "deleted"}
