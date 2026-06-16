import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from app.database import engine, Base
from app.routes import auth, documents, dashboard

# Load environment variables
load_dotenv()

# Create tables on startup if they don't exist
# For production systems, migration tools like Alembic are preferred,
# but automatic creation via Base.metadata.create_all is perfect for deployment initializations.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Enterprise Document Management System (EDMS) API",
    description="A secure enterprise document management API featuring RBAC, JWT, and versioning.",
    version="1.0.0",
)

# CORS middleware config for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Route Routers
app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(dashboard.router)

@app.get("/")
def health_check():
    return {
        "status": "healthy",
        "app": "Enterprise Document Management System API",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
