import asyncio
import motor.motor_asyncio
from bson import ObjectId
from datetime import datetime

MONGO_URL = "mongodb://localhost:27017"
DB_NAME = "gmsphere"

async def super_fix():
    client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    # 1. Get all users
    users = await db.users.find().to_list(100)
    user_map = {u["email"]: str(u["_id"]) for u in users}
    
    # 2. Identify the Chetan accounts
    chetan1 = user_map.get("chethan@gmail.com")
    chetan2 = user_map.get("chetanpw75@gmail.com")
    jeevan = user_map.get("jeevan@gmail.com")
    
    if not chetan2:
        print("Chetan (chetanpw75@gmail.com) not found!")
        # Try to find any other chetan
        other_chetans = [u for u in users if "chetan" in u["full_name"].lower()]
        if other_chetans:
            chetan2 = str(other_chetans[0]["_id"])
            print(f"Using {other_chetans[0]['email']} as Chetan 2")

    # 3. Create a conversation for Chetan 2
    if chetan2 and jeevan:
        conv = await db.conversations.find_one({
            "type": "direct",
            "participants": {"$all": [chetan2, jeevan]}
        })
        if not conv:
            res = await db.conversations.insert_one({
                "type": "direct",
                "participants": [chetan2, jeevan],
                "last_message": {"text": "Hey! Did you see the new update?", "sent_at": datetime.utcnow()},
                "created_at": datetime.utcnow()
            })
            conv_id = str(res.inserted_id)
        else:
            conv_id = str(conv["_id"])
            
        await db.messages.insert_one({
            "conversation_id": conv_id, "sender_id": jeevan, "content": "Hey Chetan, welcome to the app!",
            "type": "text", "seen_by": [jeevan], "created_at": datetime.utcnow()
        })
        print(f"Added chat for Chetan 2 ({conv_id})")

    # 4. Ensure requests are visible
    # Create another requester "Arjun R" sending a request to Chetan 2
    arjun = user_map.get("arjun@gmail.com")
    if chetan2 and arjun:
        await db.users.update_one({"_id": ObjectId(chetan2)}, {"$addToSet": {"pending_requests": arjun}})
        await db.notifications.insert_one({
            "recipient_id": chetan2,
            "type": "follow_request",
            "actor_id": arjun,
            "message": "Arjun R sent you a connection request",
            "is_read": False,
            "created_at": datetime.utcnow()
        })
        print("Added request from Arjun to Chetan 2")

    print("Super fix complete!")

if __name__ == "__main__":
    asyncio.run(super_fix())
