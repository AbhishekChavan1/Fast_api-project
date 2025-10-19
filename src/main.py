from fastapi import FastAPI
from fastapi.responses import FileResponse
from backend.web.task_routes import router as task_router
from backend.web.user_routes import router as user_router
from backend.web.auth_routes import router as auth_router
from backend.auth.oauth2 import SECRET_KEY
from logger import logger
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

app = FastAPI(title="Task Manager API", version="1.0.0")
app.include_router(task_router)
app.include_router(user_router)
app.include_router(auth_router)

# Configure CORS
origins = [
    "http://localhost:3000",
    "http://localhost:8000",  # For frontend served by FastAPI
    "http://127.0.0.1:3000",
    "http://127.0.0.1:8000",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    logger.info("Starting Task Manager API...")
    logger.info(f"Using SECRET_KEY: {SECRET_KEY[:5]}***")  # Log partial secret key for debugging

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down Task Manager API...")

@app.get("/api/health")
def health_check():
    """Health check endpoint"""
    return {"status": "ok"}

@app.get("/api/debug/users")
def debug_users():
    """Debug endpoint to see all users in database"""
    try:
        from backend.data.user_data import get_all_users
        users = get_all_users()
        return {
            "users": [
                {
                    "id": u.id,
                    "username": u.username,
                    "email": u.email,
                    "is_active": u.is_active
                }
                for u in users
            ]
        }
    except Exception as e:
        return {"error": str(e)}

# Serve static files for frontend (CSS, JS)
frontend_dir = os.path.join(os.path.dirname(__file__), "frontend")
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

@app.get("/")
async def serve_frontend():
    """Serve the frontend HTML"""
    index_path = os.path.join(frontend_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Frontend not found. Please check if frontend files exist."}