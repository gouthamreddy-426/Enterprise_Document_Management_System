from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import List, Optional

# --- User Schemas ---

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    role: str = Field(default="employee", pattern="^(admin|employee)$")

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserOut(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    username: str
    role: str

# --- Version Schemas ---

class VersionOut(BaseModel):
    id: int
    document_id: int
    version_number: int
    filepath: str
    filesize: int
    created_at: datetime
    uploaded_by: int

    class Config:
        from_attributes = True

# --- Document Schemas ---

class DocumentBase(BaseModel):
    filename: str

class DocumentUpdate(BaseModel):
    filename: str = Field(..., min_length=1)

class DocumentOut(BaseModel):
    id: int
    filename: str
    filepath: str
    filetype: str
    filesize: int
    uploaded_by: int
    upload_date: datetime
    current_version: int = 1
    versions: List[VersionOut] = []

    class Config:
        from_attributes = True

# --- Dashboard Schemas ---

class RecentUpload(BaseModel):
    filename: str
    uploaded_by: str
    upload_date: datetime

class ActiveUser(BaseModel):
    username: str
    upload_count: int

class DashboardStats(BaseModel):
    total_users: int
    total_documents: int
    total_storage_bytes: int
    recent_uploads: List[RecentUpload]
    most_active_users: List[ActiveUser]
