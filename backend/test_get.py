import asyncio
import motor.motor_asyncio
from bson import ObjectId

MONGO_URL = "mongodb://localhost:27017"
DB_NAME = "gmsphere"

async def test_get():
    client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    # 1. Get Chetan 2
    chetan = await db.users.find_one({"email": "chetanpw75@gmail.com"})
    if not chetan:
        print("Chetan not found")
        return
    
    uid = str(chetan["_id"])
    print(f"Testing for Chetan ({uid})")
    
    # 2. Check Notifications
    notifs = await db.notifications.find({"recipient_id": uid}).to_list(10)
    print(f"Notifications count: {len(notifs)}")
    for n in notifs:
        print(f"  - {n['type']}: {n['message']}")
        
    # 3. Check Conversations
    convs = await db.conversations.find({"participants": uid}).to_list(10)
    print(f"Conversations count: {len(convs)}")
    for c in convs:
        print(f"  - Participants: {c['participants']}")

if __name__ == "__main__":
    asyncio.run(test_get())
