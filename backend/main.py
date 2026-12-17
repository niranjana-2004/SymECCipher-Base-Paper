
from fastapi import FastAPI

from backend.database.database import Base, engine
from backend.database import models

from backend.routes.key_routes import router as key_router
from backend.routes.encryption_routes import router as encryption_router
from backend.routes.user_routes import router as user_router
from backend.routes.doctor_routes import router as doctor_router
from backend.routes.ml_routes import router as ml_router
from fastapi.middleware.cors import CORSMiddleware

# Create database tables
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="SymECCipher",
    description="Hybrid ECC-AES Encryption Framework",
    version="1.0.0"
)

# Allow the React frontend to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Register API routes
app.include_router(key_router)
app.include_router(encryption_router)
app.include_router(user_router)
app.include_router(doctor_router)
app.include_router(ml_router)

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
