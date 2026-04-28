from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from app.database import get_db
from app.middleware.auth import get_current_user
from app.utils.upload import save_upload
from bson import ObjectId
from datetime import datetime

router = APIRouter(prefix="/groups", tags=["groups"])


def serialize(doc):
    doc["id"] = str(doc["_id"])
    doc.pop("_id", None)
    return doc


@router.get("/")
async def list_groups(current_user=Depends(get_current_user)):
    db = get_db()
    groups = await db.groups.find({"members": current_user["id"]}).to_list(50)
    return [serialize(g) for g in groups]


@router.get("/search")
async def search_groups(q: str, current_user=Depends(get_current_user)):
    db = get_db()
    regex = {"$regex": q, "$options": "i"}
    groups = await db.groups.find({"$or": [{"name": regex}, {"description": regex}]}).limit(20).to_list(20)
    return [serialize(g) for g in groups]


@router.post("/", status_code=201)
async def create_group(data: dict, current_user=Depends(get_current_user)):
    db = get_db()
    # Create linked conversation
    conv = {
        "type": "group",
        "participants": [current_user["id"]],
        "group_name": data.get("name"),
        "group_photo": None,
        "admin": current_user["id"],
        "last_message": None,
        "created_at": datetime.utcnow(),
    }
    conv_result = await db.conversations.insert_one(conv)
    doc = {
        "name": data.get("name"),
        "description": data.get("description", ""),
        "category": data.get("category", "general"),
        "photo": None,
        "admin": current_user["id"],
        "members": [current_user["id"]],
        "conversation_id": str(conv_result.inserted_id),
        "created_at": datetime.utcnow(),
    }
    result = await db.groups.insert_one(doc)
    doc["id"] = str(result.inserted_id)
    doc.pop("_id", None)
    return doc


@router.get("/{group_id}")
async def get_group(group_id: str, current_user=Depends(get_current_user)):
    db = get_db()
    group = await db.groups.find_one({"_id": ObjectId(group_id)})
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    return serialize(group)


@router.post("/{group_id}/join")
async def join_group(group_id: str, current_user=Depends(get_current_user)):
    db = get_db()
    group = await db.groups.find_one({"_id": ObjectId(group_id)})
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    user_id = current_user["id"]
    if user_id in group.get("members", []):
        # Leave
        await db.groups.update_one({"_id": ObjectId(group_id)}, {"$pull": {"members": user_id}})
        await db.conversations.update_one(
            {"_id": ObjectId(group["conversation_id"])}, {"$pull": {"participants": user_id}}
        )
        return {"status": "left"}
    else:
        await db.groups.update_one({"_id": ObjectId(group_id)}, {"$addToSet": {"members": user_id}})
        await db.conversations.update_one(
            {"_id": ObjectId(group["conversation_id"])}, {"$addToSet": {"participants": user_id}}
        )
        return {"status": "joined"}


@router.post("/{group_id}/photo")
async def upload_group_photo(group_id: str, file: UploadFile = File(...), current_user=Depends(get_current_user)):
    db = get_db()
    url = await save_upload(file, "groups")
    await db.groups.update_one({"_id": ObjectId(group_id)}, {"$set": {"photo": url}})
    return {"photo": url}
