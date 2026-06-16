# Enterprise Document Management System (EDMS)

A complete, production-ready **Enterprise Document Management System (EDMS)** built using Python, FastAPI, Supabase (PostgreSQL), JWT Authentication, SQLAlchemy ORM, and Streamlit.

This project showcases clean code practices, role-based access control (RBAC), database relationships, version control history, and beautiful glassmorphic frontend styling. It is deployment-ready and suitable for a Software Engineer internship resume.

---

## Architecture Overview

- **Backend (FastAPI)**: High-performance, async-ready REST APIs. Standardized token-based authentication (OAuth2 & JWT).
- **ORM (SQLAlchemy)**: Database mapping and querying with cascade deletions and relationship properties.
- **Database (Supabase PostgreSQL)**: Fully relational database hosting the schema (Users, Documents, Document Versions).
- **Frontend (Streamlit)**: Modern, highly responsive user interface with custom CSS injections and dynamic state caching.

---

## Features

1. **User Authentication & Authorization**:
   - Registration and Login with secure password hashing (`bcrypt`).
   - JWT token generation and role-based route protection (`Admin` vs. `Employee`).
2. **Document Lifecycle Management**:
   - Secure uploads (PDF, DOCX, TXT) limited to 10MB by default.
   - Metadata tracking (file size, extension, upload date, owner).
   - Document actions: Download, Rename, and Delete.
3. **Advanced Version Control**:
   - Infinite version history for each document.
   - Automatic version number increments.
   - Ability to review past revisions, download old versions, and rollback/restore active files to a historic copy.
4. **Deep Index Search**:
   - Filter documents by name, type, uploader, or date.
5. **Interactive Dashboard**:
   - High-level KPIs (Total Users, Document count, Storage consumed).
   - Dynamic tables indicating recent uploads and active uploader metrics.

---

## Setup & Running Instructions

### 1. Prerequisites
- Python 3.9+ installed.
- A Supabase account and PostgreSQL Database.

### 2. Database Configuration (Supabase)
1. Go to [Supabase](https://supabase.com) and create a new project.
2. Navigate to your project **Settings** -> **Database**.
3. Under **Connection string**, copy the URL (Uri format).
4. Save it to replace the `DATABASE_URL` in your `.env` file.

### 3. Environment Variables
Create a file named `.env` in the root directory:
```env
DATABASE_URL=your_supabase_postgresql_connection_string
JWT_SECRET=generate_a_secure_random_key_here
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
UPLOAD_DIR=uploads
MAX_FILE_SIZE_MB=10
```

### 4. Installation
```bash
pip install -r requirements.txt
```

### 5. Running the Backend API
Start the FastAPI server using Uvicorn:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
Once running, you can explore the interactive API docs at:
- Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

### 6. Running the Frontend App
Start the Streamlit application:
```bash
streamlit run streamlit_app.py
```
Open [http://localhost:8501](http://localhost:8501) in your browser.
