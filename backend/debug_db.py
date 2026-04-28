import asyncio
import motor.motor_asyncio
from bson import ObjectId

MONGO_URL = "mongodb://localhost:27017"
DB_NAME = "gmsphere"

async def debug():
    client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    print("--- USERS ---")
    users = await db.users.find().to_list(20)
    for u in users:
        print(f"ID: {u['_id']} | Name: {u['full_name']} | Email: {u['email']} | Requests: {len(u.get('pending_requests', []))}")
        
    print("\n--- CONVERSATIONS ---")
    convs = await db.conversations.find().to_list(10)
    for c in convs:
        print(f"ID: {c['_id']} | Participants: {c['participants']} | Type: {c.get('type')}")
        
    print("\n--- NOTIFICATIONS ---")
    notifs = await db.notifications.find().to_list(10)
    for n in notifs:
        print(f"To: {n['recipient_id']} | Type: {n['type']} | Msg: {n['message']}")

if __name__ == "__main__":
    asyncio.run(debug())
