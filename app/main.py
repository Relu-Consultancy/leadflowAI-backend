from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings

from app.api.routers import users, stats, visualization

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Backend for Monitoring Google Sheets dynamically within Drive Folders",
    version="1.0.0"
)

# Standard CORS behavior for external frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(users.router, prefix="/api/users", tags=["Users/Folders"])
app.include_router(stats.router, prefix="/api/stats", tags=["Statistics"])
app.include_router(visualization.router, prefix="/api/visualization", tags=["Visualization Data"])

@app.get("/")
def root():
    return {"message": "Welcome to Leadflow AI Google Sheets Monitor API"}
