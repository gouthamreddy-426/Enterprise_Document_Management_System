from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from app.database import get_db
from app.models import User, Document
from app.schemas import DashboardStats, RecentUpload, ActiveUser
from app.auth import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("", response_model=DashboardStats)
def get_dashboard_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Total Users
    total_users = db.query(func.count(User.id)).scalar() or 0

    # Total Documents & Storage
    # Admin sees total, Employees see total of their own or is it global for dashboard overview?
    # Let's show full analytics for admin, and user-scoped stats if employee.
    # The prompt says: "Admin can manage all documents, User can manage only their own documents"
    # For a general dashboard, let's scope documents and storage based on role to be fully secure!
    
    doc_query = db.query(Document)
    if current_user.role != "admin":
        doc_query = doc_query.filter(Document.uploaded_by == current_user.id)
        
    total_documents = doc_query.count()
    
    # Calculate storage size
    total_storage = db.query(func.sum(Document.filesize))
    if current_user.role != "admin":
        total_storage = total_storage.filter(Document.uploaded_by == current_user.id)
    total_storage_bytes = total_storage.scalar() or 0

    # Recent Uploads
    recent_query = db.query(Document).order_by(desc(Document.upload_date))
    if current_user.role != "admin":
        recent_query = recent_query.filter(Document.uploaded_by == current_user.id)
    
    # Join with User to get username
    recent_uploads_raw = recent_query.limit(5).all()
    recent_uploads = [
        RecentUpload(
            filename=doc.filename,
            uploaded_by=doc.uploader.username,
            upload_date=doc.upload_date
        )
        for doc in recent_uploads_raw
    ]

    # Most Active Users (Only showing global metrics to Admins, for employees we just show their own rank or simple list)
    active_users = []
    if current_user.role == "admin":
        # Group by user and count documents
        active_users_query = (
            db.query(User.username, func.count(Document.id).label("upload_count"))
            .join(Document, Document.uploaded_by == User.id)
            .group_by(User.id)
            .order_by(desc("upload_count"))
            .limit(5)
            .all()
        )
        active_users = [
            ActiveUser(username=row.username, upload_count=row.upload_count)
            for row in active_users_query
        ]
    else:
        # Just show the current employee count
        active_users = [
            ActiveUser(username=current_user.username, upload_count=total_documents)
        ]

    return DashboardStats(
        total_users=total_users,
        total_documents=total_documents,
        total_storage_bytes=total_storage_bytes,
        recent_uploads=recent_uploads,
        most_active_users=active_users
    )
