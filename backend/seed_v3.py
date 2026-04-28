import asyncio
import motor.motor_asyncio
from bson import ObjectId
from datetime import datetime

MONGO_URL = "mongodb://localhost:27017"
DB_NAME = "gmsphere"

async def seed_groups_and_images():
    client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    # Get all demo users
    users = await db.users.find().to_list(100)
    user_map = {u["email"]: str(u["_id"]) for u in users}
    
    # 1. Find Chetan account
    chetan_id = user_map.get("chetanpw75@gmail.com") or user_map.get("chethan@gmail.com")
    
    if not chetan_id:
        print("Chetan account not found!")
        return
        
    print(f"Using Chetan ID: {chetan_id}")
    
    # 2. Create Demo Groups
    groups = [
        {
            "name": "Tech Innovators Club",
            "description": "A place for tech enthusiasts to collaborate on open-source projects, discuss AI, and prepare for hackathons.",
            "members": [chetan_id] + [str(u["_id"]) for u in users if str(u["_id"]) != chetan_id][:3],
            "admin_id": chetan_id,
            "group_photo": "https://images.unsplash.com/photo-1531482615713-2afd69097998?w=200&h=200&fit=crop",
            "created_at": datetime.utcnow()
        },
        {
            "name": "Final Year Project Discussion",
            "description": "Group for discussing final year project ideas, sharing resources, and finding team members.",
            "members": [chetan_id, user_map.get("jeevan@gmail.com", "")],
            "admin_id": user_map.get("jeevan@gmail.com", chetan_id),
            "group_photo": "https://images.unsplash.com/photo-1522071820081-009f0129c71c?w=200&h=200&fit=crop",
            "created_at": datetime.utcnow()
        }
    ]
    
    # Remove empty strings from members if any
    for g in groups:
        g["members"] = [m for m in g["members"] if m]
    
    print("Seeding groups...")
    for group_data in groups:
        existing = await db.groups.find_one({"name": group_data["name"]})
        if not existing:
            await db.groups.insert_one(group_data)
            print(f"Created group: {group_data['name']}")
    
    # 3. Add Posts with Images
    posts_with_media = [
        {
            "author_id": chetan_id,
            "content": "Just attended an amazing workshop on Machine Learning! The future of AI is bright. 🚀🤖 #ML #Tech",
            "media": [
                {"type": "image", "url": "https://images.unsplash.com/photo-1555949963-ff9fe0c870eb?w=600&h=400&fit=crop"}
            ],
            "likes": [user_map.get("jeevan@gmail.com"), user_map.get("arjun@gmail.com")],
            "comments": [],
            "visibility": "public",
            "created_at": datetime.utcnow()
        },
        {
            "author_id": user_map.get("jeevan@gmail.com", chetan_id),
            "content": "Campus looks beautiful today after the rain! 🌧️🍃",
            "media": [
                {"type": "image", "url": "https://images.unsplash.com/photo-1562774053-701939374585?w=600&h=400&fit=crop"}
            ],
            "likes": [chetan_id],
            "comments": [
                {"user_id": chetan_id, "usn": "1GM21CS999", "full_name": "Chetan", "text": "Absolutely stunning!", "created_at": datetime.utcnow()}
            ],
            "visibility": "public",
            "created_at": datetime.utcnow()
        },
        {
            "author_id": user_map.get("apoorva@gmail.com", chetan_id),
            "content": "Study session for upcoming internals. We got this! 📚✍️",
            "media": [
                {"type": "image", "url": "https://images.unsplash.com/photo-1523240795612-9a054b0db644?w=600&h=400&fit=crop"}
            ],
            "likes": [chetan_id, user_map.get("jeevan@gmail.com")],
            "comments": [],
            "visibility": "public",
            "created_at": datetime.utcnow()
        }
    ]
    
    # Remove none from likes
    for p in posts_with_media:
        p["likes"] = [l for l in p["likes"] if l]
        
    print("Seeding posts with media...")
    for post in posts_with_media:
        await db.posts.insert_one(post)
        
    print("Seeding complete!")

if __name__ == "__main__":
    asyncio.run(seed_groups_and_images())
