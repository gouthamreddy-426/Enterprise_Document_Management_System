from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, BigInteger
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class User(Base):
    __tablename__ = "edms_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, default="employee", nullable=False)  # admin, employee
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    documents = relationship("Document", back_populates="uploader", cascade="all, delete-orphan")
    versions = relationship("DocumentVersion", back_populates="uploader")


class Document(Base):
    __tablename__ = "edms_documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    filepath = Column(String, nullable=False)
    filetype = Column(String, nullable=False)
    filesize = Column(BigInteger, nullable=False)  # size in bytes
    uploaded_by = Column(Integer, ForeignKey("edms_users.id", ondelete="CASCADE"), nullable=False)
    upload_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    uploader = relationship("User", back_populates="documents")
    versions = relationship("DocumentVersion", back_populates="document", cascade="all, delete-orphan", order_by="DocumentVersion.version_number")


class DocumentVersion(Base):
    __tablename__ = "edms_document_versions"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("edms_documents.id", ondelete="CASCADE"), nullable=False)
    version_number = Column(Integer, nullable=False)
    filepath = Column(String, nullable=False)
    filesize = Column(BigInteger, nullable=False)  # size in bytes for the version
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    uploaded_by = Column(Integer, ForeignKey("edms_users.id"), nullable=False)

    # Relationships
    document = relationship("Document", back_populates="versions")
    uploader = relationship("User", back_populates="versions")
