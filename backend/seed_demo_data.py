import asyncio
import motor.motor_asyncio
import bcrypt
from datetime import datetime
from bson import ObjectId

MONGO_URL = "mongodb://localhost:27017"
DB_NAME = "gmsphere"

async def seed():
    client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    # Hash password
    password = "password123"
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    users_data = [
        {"full_name": "Jeevan Naik H", "email": "jeevan@gmail.com", "usn": "1GM21CS001", "dept": "CS"},
        {"full_name": "Chethan C H", "email": "chethan@gmail.com", "usn": "1GM21CS002", "dept": "IS"},
        {"full_name": "Arjun R", "email": "arjun@gmail.com", "usn": "1GM21CS003", "dept": "EC"},
        {"full_name": "Apoorva", "email": "apoorva@gmail.com", "usn": "1GM21CS004", "dept": "CS"},
    ]
    
    user_ids = []
    
    print("Seeding users...")
    for u in users_data:
        # Check if exists
        existing = await db.users.find_one({"email": u["email"]})
        if existing:
            user_ids.append(str(existing["_id"]))
            continue
            
        doc = {
            "email": u["email"],
            "full_name": u["full_name"],
            "usn": u["usn"],
            "password_hash": hashed,
            "department": u["dept"],
            "year": 3,
            "bio": f"Hi, I'm {u['full_name']}! Student at GMIT.",
            "skills": ["React", "Python", "Collaboration"],
            "profile_photo": f"https://ui-avatars.com/api/?name={u['full_name'].replace(' ', '+')}&background=random",
            "followers": [],
            "following": [],
            "pending_requests": [],
            "is_online": False,
            "created_at": datetime.utcnow()
        }
        result = await db.users.insert_one(doc)
        user_ids.append(str(result.inserted_id))
        
    print(f"Created/Found {len(user_ids)} users.")
    
    # Connect them all
    print("Connecting users...")
    for i, uid in enumerate(user_ids):
        others = [o for o in user_ids if o != uid]
        await db.users.update_one(
            {"_id": ObjectId(uid)},
            {"$set": {"followers": others, "following": others}}
        )
        
    # Create some posts
    print("Creating posts...")
    posts = [
        {"author_id": user_ids[0], "content": "Just joined GMSphere! Excited to connect with everyone. 🚀"},
        {"author_id": user_ids[1], "content": "Working on a new project in the Innovation Lab. Anyone want to collaborate?"},
        {"author_id": user_ids[2], "content": "The campus looks beautiful today! 🏫 #GMIT #CampusLife"},
        {"author_id": user_ids[3], "content": "Studying for the internals. Coffee is my best friend right now. ☕"},
    ]
    
    for p in posts:
        post_doc = {
            "author_id": p["author_id"],
            "content": p["content"],
            "media": [],
            "likes": user_ids[:2], # First two users like every post
            "comments": [],
            "visibility": "public",
            "created_at": datetime.utcnow()
        }
        await db.posts.insert_one(post_doc)
        
    print("Seeding complete!")

if __name__ == "__main__":
    asyncio.run(seed())
