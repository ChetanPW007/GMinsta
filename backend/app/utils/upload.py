import os
import uuid
import aiofiles
from fastapi import UploadFile
from app.config import UPLOAD_DIR

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
ALLOWED_AUDIO_TYPES = {"audio/mpeg", "audio/wav", "audio/ogg", "audio/webm"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


async def save_upload(file: UploadFile, subfolder: str = "misc") -> str:
    """Save an uploaded file and return its public URL path."""
    os.makedirs(os.path.join(UPLOAD_DIR, subfolder), exist_ok=True)
    ext = file.filename.split(".")[-1] if "." in file.filename else "bin"
    filename = f"{uuid.uuid4().hex}.{ext}"
    path = os.path.join(UPLOAD_DIR, subfolder, filename)
    async with aiofiles.open(path, "wb") as f:
        content = await file.read()
        await f.write(content)
    return f"/uploads/{subfolder}/{filename}"
