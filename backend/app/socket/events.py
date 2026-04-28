import socketio
from app.database import get_db
from bson import ObjectId
from datetime import datetime
from app.utils.jwt import decode_token

sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins="*")

# Mapping of user_id to socket session id
user_sessions = {}

@sio.event
async def connect(sid, environ, auth):
    if not auth or 'token' not in auth:
        return False
    
    token = auth['token']
    payload = decode_token(token)
    if not payload:
        return False
        
    user_id = payload.get("sub")
    if not user_id:
        return False
        
    # Store session
    user_sessions[sid] = user_id
    
    # Mark user as online
    db = get_db()
    if db is not None:
        await db.users.update_one(
            {"_id": ObjectId(user_id)}, 
            {"$set": {"is_online": True, "last_seen": datetime.utcnow()}}
        )
        # Notify others (this could be optimized)
        await sio.emit("user_status", {"user_id": user_id, "is_online": True})
        
        # Auto-join user to their conversation rooms
        convs = await db.conversations.find({"participants": user_id}).to_list(100)
        for conv in convs:
            await sio.enter_room(sid, str(conv["_id"]))
            
        # Join a personal room for direct notifications
        await sio.enter_room(sid, f"user_{user_id}")

    print(f"Client {sid} connected as user {user_id}")
    return True


@sio.event
async def disconnect(sid):
    user_id = user_sessions.pop(sid, None)
    if user_id:
        db = get_db()
        if db is not None:
            # Check if user has other active sessions (simplification: just mark offline)
            # In a real app, you might want to count sessions
            await db.users.update_one(
                {"_id": ObjectId(user_id)}, 
                {"$set": {"is_online": False, "last_seen": datetime.utcnow()}}
            )
            await sio.emit("user_status", {"user_id": user_id, "is_online": False})
    print(f"Client {sid} disconnected")


@sio.event
async def typing(sid, data):
    """
    data = { "conversation_id": "...", "is_typing": True }
    """
    user_id = user_sessions.get(sid)
    if not user_id:
        return
        
    room = data.get("conversation_id")
    if room:
        await sio.emit("user_typing", {
            "conversation_id": room,
            "user_id": user_id,
            "is_typing": data.get("is_typing", True)
        }, room=room, skip_sid=sid)


@sio.event
async def new_message(sid, data):
    # Depending on architecture, client might emit new messages here
    # OR send them via REST API and the REST API triggers a socket event.
    # We'll support emitting the event to the room if sent via socket,
    # or rely on REST API triggering an emit (better for file uploads).
    pass
