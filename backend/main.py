
from fastapi import FastAPI

from backend.database.database import Base, engine
from backend.database import models
from backend.routes.key_routes import router as key_router
from backend.routes.encryption_routes import router as encryption_router

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SymECCipher",
    description="Hybrid ECC-AES Encryption Framework",
    version="1.0.0"
)

# Register API routes
app.include_router(key_router)
app.include_router(encryption_router)

@app.get("/")
def home():
    return {
        "message": "SymECCipher API is running successfully",
        "status": "active"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
