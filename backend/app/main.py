from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, FileResponse
import socketio
import os

from app.config import UPLOAD_DIR
from app.database import connect_db, close_db
from app.routers import auth, users, posts, messages, groups, notifications
from app.socket.events import sio

app = FastAPI(
    title="GMSphere API",
    description="Backend API for GM University Social Networking Platform",
    version="1.0.0"
)

@app.get("/")
async def root():
    return {"message": "Welcome to GMSphere API!", "status": "Online"}

# CORS middleware
origins = os.getenv("ALLOWED_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Startup and shutdown events
@app.on_event("startup")
async def startup_db_client():
    await connect_db()
    # Ensure upload directory exists
    os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.on_event("shutdown")
async def shutdown_db_client():
    await close_db()

# Include routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(posts.router)
app.include_router(messages.router)
app.include_router(groups.router)
app.include_router(notifications.router)

# Ensure upload directory exists before mounting
os.makedirs(UPLOAD_DIR, exist_ok=True)
# Mount static files (uploads)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# Mount Socket.IO app
socket_app = socketio.ASGIApp(sio, other_asgi_app=app)

# Serve Frontend in Production
frontend_path = os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
    
    # Catch-all route for SPA (React Router)
    @app.exception_handler(404)
    async def custom_404_handler(request, __):
        if request.url.path.startswith("/api"):
            return JSONResponse(status_code=404, content={"detail": "Not Found"})
        return FileResponse(os.path.join(frontend_path, "index.html"))

# The ASGI application we'll run using uvicorn
# Note: we need to run socket_app when running uvicorn
