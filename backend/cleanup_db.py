import asyncio
import motor.motor_asyncio

MONGO_URL = "mongodb://localhost:27017"
DB_NAME = "gmsphere"

async def cleanup():
    client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    try:
        await db.users.drop_index("username_1")
        print("Dropped username_1 index")
    except Exception as e:
        print(f"Error dropping index (it might not exist): {e}")
        
    # Also drop existing demo users to start clean
    emails = ["jeevan@gmail.com", "chethan@gmail.com", "arjun@gmail.com", "apoorva@gmail.com"]
    await db.users.delete_many({"email": {"$in": emails}})
    print("Cleaned up existing demo users.")

if __name__ == "__main__":
    asyncio.run(cleanup())
