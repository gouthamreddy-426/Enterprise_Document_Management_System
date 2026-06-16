import os
import shutil
from fastapi import UploadFile, HTTPException, status
from sqlalchemy.orm import Session
from dotenv import load_dotenv

from app.models import Document, DocumentVersion, User

load_dotenv()
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "10"))

# Ensure uploads directory exists
os.makedirs(UPLOAD_DIR, exist_ok=True)

def validate_file(file: UploadFile) -> str:
    """Validate that the file type is supported and get file extension."""
    filename = file.filename
    ext = os.path.splitext(filename)[1].lower()
    allowed_extensions = {".pdf", ".docx", ".doc", ".txt"}
    if ext not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type. Allowed: PDF, DOCX, DOC, TXT"
        )
    return ext

def save_uploaded_file(file: UploadFile, filename: str) -> tuple[str, int]:
    """Saves file to upload directory and returns relative filepath and file size."""
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    # Write file stream chunks
    size = 0
    try:
        with open(file_path, "wb") as buffer:
            while chunk := file.file.read(1024 * 1024):  # 1MB chunks
                size += len(chunk)
                if size > MAX_FILE_SIZE_MB * 1024 * 1024:
                    # Clean up
                    buffer.close()
                    os.remove(file_path)
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail=f"File exceeds maximum size limit of {MAX_FILE_SIZE_MB}MB"
                    )
                buffer.write(chunk)
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to write file to disk: {str(e)}"
        )
        
    return file_path, size

def remove_file(filepath: str):
    """Safely removes a file from disk if it exists."""
    if os.path.exists(filepath):
        try:
            os.remove(filepath)
        except Exception:
            pass  # Silent fail for cleanup stability
