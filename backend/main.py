from fastapi import FastAPI

app = FastAPI(
    title="SymECCipher",
    description="Hybrid ECC-AES Encryption Framework",
    version="1.0.0"
)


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