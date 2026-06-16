import os
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_

from app.database import get_db
from app.models import Document, DocumentVersion, User
from app.schemas import DocumentOut, DocumentUpdate, VersionOut
from app.auth import get_current_user
from app.services.doc_service import validate_file, save_uploaded_file, remove_file

router = APIRouter(prefix="/documents", tags=["Documents"])

@router.post("/upload", response_model=DocumentOut, status_code=status.HTTP_201_CREATED)
def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Validate extension
    ext = validate_file(file)
    original_filename = file.filename

    # Create document record to get ID
    new_doc = Document(
        filename=original_filename,
        filepath="",  # will update once saved
        filetype=ext,
        filesize=0,   # will update once saved
        uploaded_by=current_user.id
    )
    db.add(new_doc)
    db.commit()
    db.refresh(new_doc)

    # Make target filename unique: docs/{doc_id}_v1{ext}
    target_filename = f"doc_{new_doc.id}_v1{ext}"
    
    try:
        file_path, size = save_uploaded_file(file, target_filename)
    except Exception as e:
        db.delete(new_doc)
        db.commit()
        raise e

    # Update document with correct filepath and size
    new_doc.filepath = file_path
    new_doc.filesize = size

    # Create the Version 1 record
    v1 = DocumentVersion(
        document_id=new_doc.id,
        version_number=1,
        filepath=file_path,
        filesize=size,
        uploaded_by=current_user.id
    )
    db.add(v1)
    db.commit()
    db.refresh(new_doc)
    
    # Structure custom output
    result = DocumentOut.model_validate(new_doc)
    result.current_version = 1
    return result

@router.get("", response_model=List[DocumentOut])
def list_documents(
    search: Optional[str] = None,
    filetype: Optional[str] = None,
    uploader: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Document)

    # RBAC: Non-admin can only see their own files
    if current_user.role != "admin":
        query = query.filter(Document.uploaded_by == current_user.id)

    # Search filters
    filters = []
    if search:
        filters.append(Document.filename.ilike(f"%{search}%"))
    if filetype:
        filters.append(Document.filetype.ilike(f"%{filetype}%"))
    if uploader and current_user.role == "admin":
        # Filter by uploader username
        query = query.join(User, Document.uploaded_by == User.id).filter(User.username.ilike(f"%{uploader}%"))

    if filters:
        query = query.filter(and_(*filters))

    documents = query.all()
    
    results = []
    for doc in documents:
        # Get latest version number
        latest_version = max([v.version_number for v in doc.versions]) if doc.versions else 1
        doc_out = DocumentOut.model_validate(doc)
        doc_out.current_version = latest_version
        results.append(doc_out)
        
    return results

@router.get("/{id}", response_model=DocumentOut)
def get_document(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    doc = db.query(Document).filter(Document.id == id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # RBAC Check
    if current_user.role != "admin" and doc.uploaded_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this document")

    latest_version = max([v.version_number for v in doc.versions]) if doc.versions else 1
    doc_out = DocumentOut.model_validate(doc)
    doc_out.current_version = latest_version
    return doc_out

@router.put("/{id}", response_model=DocumentOut)
def rename_document(
    id: int,
    payload: DocumentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    doc = db.query(Document).filter(Document.id == id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # RBAC Check
    if current_user.role != "admin" and doc.uploaded_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to rename this document")

    # Keep file extension same, just rename base file name representation
    _, ext = os.path.splitext(payload.filename)
    if not ext:
        # preserve original extension if user did not provide it
        _, orig_ext = os.path.splitext(doc.filename)
        payload.filename = f"{payload.filename}{orig_ext}"
        
    doc.filename = payload.filename
    db.commit()
    db.refresh(doc)
    
    latest_version = max([v.version_number for v in doc.versions]) if doc.versions else 1
    doc_out = DocumentOut.model_validate(doc)
    doc_out.current_version = latest_version
    return doc_out

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    doc = db.query(Document).filter(Document.id == id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # RBAC Check
    if current_user.role != "admin" and doc.uploaded_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this document")

    # Delete all physical version files
    for version in doc.versions:
        remove_file(version.filepath)

    db.delete(doc)
    db.commit()
    return None

@router.get("/{id}/download")
def download_active_version(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    doc = db.query(Document).filter(Document.id == id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # RBAC Check
    if current_user.role != "admin" and doc.uploaded_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to download this document")

    if not os.path.exists(doc.filepath):
        raise HTTPException(status_code=404, detail="Physical file missing from storage")

    return FileResponse(
        path=doc.filepath,
        filename=doc.filename,
        media_type="application/octet-stream"
    )

# --- Version Control Endpoints ---

@router.post("/{id}/version", response_model=DocumentOut, status_code=status.HTTP_201_CREATED)
def upload_new_version(
    id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    doc = db.query(Document).filter(Document.id == id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # RBAC Check
    if current_user.role != "admin" and doc.uploaded_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to modify this document")

    # Validate file type matches or is valid
    ext = validate_file(file)
    
    # Increment version
    latest_version_num = max([v.version_number for v in doc.versions]) if doc.versions else 1
    new_version_num = latest_version_num + 1

    # Format filename: doc_{doc_id}_v{new_version}{ext}
    target_filename = f"doc_{doc.id}_v{new_version_num}{ext}"
    
    file_path, size = save_uploaded_file(file, target_filename)

    # Create Version record
    new_version = DocumentVersion(
        document_id=doc.id,
        version_number=new_version_num,
        filepath=file_path,
        filesize=size,
        uploaded_by=current_user.id
    )
    db.add(new_version)
    
    # Update master document to point to the latest active version file
    doc.filepath = file_path
    doc.filesize = size
    
    db.commit()
    db.refresh(doc)
    
    doc_out = DocumentOut.model_validate(doc)
    doc_out.current_version = new_version_num
    return doc_out

@router.get("/{id}/versions", response_model=List[VersionOut])
def get_version_history(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    doc = db.query(Document).filter(Document.id == id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # RBAC Check
    if current_user.role != "admin" and doc.uploaded_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access version history")

    return doc.versions

@router.get("/{id}/versions/{version_num}/download")
def download_specific_version(
    id: int,
    version_num: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    doc = db.query(Document).filter(Document.id == id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # RBAC Check
    if current_user.role != "admin" and doc.uploaded_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    version = db.query(DocumentVersion).filter(
        and_(DocumentVersion.document_id == id, DocumentVersion.version_number == version_num)
    ).first()

    if not version:
        raise HTTPException(status_code=404, detail="Version not found")

    if not os.path.exists(version.filepath):
        raise HTTPException(status_code=404, detail="Version file missing from storage")

    # return with name indicating version
    base, ext = os.path.splitext(doc.filename)
    download_filename = f"{base}_v{version_num}{ext}"

    return FileResponse(
        path=version.filepath,
        filename=download_filename,
        media_type="application/octet-stream"
    )

@router.post("/{id}/versions/{version_num}/restore", response_model=DocumentOut)
def restore_version(
    id: int,
    version_num: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    doc = db.query(Document).filter(Document.id == id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # RBAC Check
    if current_user.role != "admin" and doc.uploaded_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    version = db.query(DocumentVersion).filter(
        and_(DocumentVersion.document_id == id, DocumentVersion.version_number == version_num)
    ).first()

    if not version:
        raise HTTPException(status_code=404, detail="Version not found")

    # Create a new version records that copies files to a new version increment
    latest_version_num = max([v.version_number for v in doc.versions]) if doc.versions else 1
    new_version_num = latest_version_num + 1
    
    # We copy the old physical file to a new target filename
    _, ext = os.path.splitext(version.filepath)
    new_target_filename = f"doc_{doc.id}_v{new_version_num}{ext}"
    new_filepath = os.path.join(os.path.dirname(version.filepath), new_target_filename)
    
    try:
        shutil.copy2(version.filepath, new_filepath)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to copy file for version restore: {str(e)}")

    # Add Version DB record
    restored_version = DocumentVersion(
        document_id=doc.id,
        version_number=new_version_num,
        filepath=new_filepath,
        filesize=version.filesize,
        uploaded_by=current_user.id
    )
    db.add(restored_version)

    # Point doc to the new active path
    doc.filepath = new_filepath
    doc.filesize = version.filesize
    db.commit()
    db.refresh(doc)

    doc_out = DocumentOut.model_validate(doc)
    doc_out.current_version = new_version_num
    return doc_out
