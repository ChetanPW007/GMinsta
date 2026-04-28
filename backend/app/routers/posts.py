from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from app.database import get_db
from app.middleware.auth import get_current_user
from app.utils.upload import save_upload
from app.socket.events import sio
from bson import ObjectId
from datetime import datetime

router = APIRouter(prefix="/posts", tags=["posts"])


def serialize_post(post: dict) -> dict:
    post["id"] = str(post["_id"])
    post.pop("_id", None)
    return post


@router.get("/feed")
async def get_feed(skip: int = 0, limit: int = 20, current_user=Depends(get_current_user)):
    db = get_db()
    following = current_user.get("following", [])
    following.append(current_user["id"])
    posts = await db.posts.find(
        {"author_id": {"$in": following}}
    ).sort("created_at", -1).skip(skip).limit(limit).to_list(limit)

    # Enrich with author info
    result = []
    for post in posts:
        author = await db.users.find_one({"_id": ObjectId(post["author_id"])})
        post["author"] = {
            "id": str(author["_id"]),
            "full_name": author["full_name"],
            "usn": author["usn"],
            "profile_photo": author.get("profile_photo"),
        } if author else None
        result.append(serialize_post(post))
    return result


@router.post("/", status_code=201)
async def create_post(content: str, visibility: str = "public", current_user=Depends(get_current_user)):
    db = get_db()
    doc = {
        "author_id": current_user["id"],
        "content": content,
        "media": [],
        "likes": [],
        "comments": [],
        "visibility": visibility,
        "created_at": datetime.utcnow(),
    }
    result = await db.posts.insert_one(doc)
    doc["id"] = str(result.inserted_id)
    doc.pop("_id", None)
    return doc


@router.post("/{post_id}/media")
async def upload_post_media(post_id: str, file: UploadFile = File(...), current_user=Depends(get_current_user)):
    db = get_db()
    post = await db.posts.find_one({"_id": ObjectId(post_id), "author_id": current_user["id"]})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    content_type = file.content_type or ""
    kind = "image" if "image" in content_type else "video"
    url = await save_upload(file, "posts")
    media_entry = {"type": kind, "url": url}
    await db.posts.update_one({"_id": ObjectId(post_id)}, {"$push": {"media": media_entry}})
    return media_entry


@router.post("/{post_id}/like")
async def toggle_like(post_id: str, current_user=Depends(get_current_user)):
    db = get_db()
    post = await db.posts.find_one({"_id": ObjectId(post_id)})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    user_id = current_user["id"]
    if user_id in post.get("likes", []):
        await db.posts.update_one({"_id": ObjectId(post_id)}, {"$pull": {"likes": user_id}})
        return {"status": "unliked"}
    else:
        await db.posts.update_one({"_id": ObjectId(post_id)}, {"$addToSet": {"likes": user_id}})
        # Notify post author
        if post["author_id"] != user_id:
            msg = f"{current_user['full_name']} liked your post"
            await db.notifications.insert_one({
                "recipient_id": post["author_id"],
                "type": "like",
                "actor_id": user_id,
                "reference_id": post_id,
                "message": msg,
                "is_read": False,
                "created_at": datetime.utcnow(),
            })
            await sio.emit("notification_alert", {"type": "like", "message": msg}, room=f"user_{post['author_id']}")
        return {"status": "liked"}


@router.post("/{post_id}/comment")
async def add_comment(post_id: str, data: dict, current_user=Depends(get_current_user)):
    db = get_db()
    post = await db.posts.find_one({"_id": ObjectId(post_id)})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    comment = {
        "user_id": current_user["id"],
        "usn": current_user["usn"],
        "full_name": current_user["full_name"],
        "profile_photo": current_user.get("profile_photo"),
        "text": data.get("text", ""),
        "created_at": datetime.utcnow(),
    }
    await db.posts.update_one({"_id": ObjectId(post_id)}, {"$push": {"comments": comment}})
    if post["author_id"] != current_user["id"]:
        msg = f"{current_user['full_name']} commented on your post"
        await db.notifications.insert_one({
            "recipient_id": post["author_id"],
            "type": "comment",
            "actor_id": current_user["id"],
            "reference_id": post_id,
            "message": msg,
            "is_read": False,
            "created_at": datetime.utcnow(),
        })
        await sio.emit("notification_alert", {"type": "comment", "message": msg}, room=f"user_{post['author_id']}")
    return comment


@router.delete("/{post_id}")
async def delete_post(post_id: str, current_user=Depends(get_current_user)):
    db = get_db()
    result = await db.posts.delete_one({"_id": ObjectId(post_id), "author_id": current_user["id"]})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Post not found or not authorized")
    return {"status": "deleted"}


@router.get("/user/{user_id}")
async def get_user_posts(user_id: str, current_user=Depends(get_current_user)):
    db = get_db()
    posts = await db.posts.find({"author_id": user_id}).sort("created_at", -1).to_list(50)
    
    # Enrich with author info for consistent UI rendering
    author = await db.users.find_one({"_id": ObjectId(user_id)})
    author_info = {
        "id": str(author["_id"]),
        "full_name": author["full_name"],
        "usn": author["usn"],
        "profile_photo": author.get("profile_photo"),
    } if author else None

    result = []
    for post in posts:
        post["author"] = author_info
        result.append(serialize_post(post))
    return result
