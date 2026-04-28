import asyncio
import motor.motor_asyncio
from bson import ObjectId
from datetime import datetime

MONGO_URL = "mongodb://localhost:27017"
DB_NAME = "gmsphere"

async def fix_groups():
    client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    groups = await db.groups.find({"conversation_id": {"$exists": False}}).to_list(100)
    print(f"Found {len(groups)} groups without conversation_id")
    
    for group in groups:
        # Create a conversation for the group
        conv = {
            "type": "group",
            "participants": group.get("members", []),
            "group_name": group.get("name"),
            "group_photo": group.get("group_photo") or group.get("photo"),
            "admin": group.get("admin_id") or group.get("admin"),
            "last_message": {"text": "Group created!", "sent_at": datetime.utcnow()},
            "created_at": datetime.utcnow()
        }
        res = await db.conversations.insert_one(conv)
        conv_id = str(res.inserted_id)
        
        # Update group with conversation_id
        await db.groups.update_one({"_id": group["_id"]}, {"$set": {"conversation_id": conv_id}})
        print(f"Fixed group: {group['name']} -> {conv_id}")

if __name__ == "__main__":
    asyncio.run(fix_groups())
