
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from cryptography.hazmat.primitives import serialization

from backend.database.database import get_db
from backend.services.key_management_service import (
    create_recipient_keys,
    get_recipient_public_key
)

from backend.schemas import EncryptResponse

router = APIRouter(
    prefix="/recipients",
    tags=["Recipient Key Management"]
)


@router.post("/{recipient_id}/register")
def register_recipient(
    recipient_id: str,
    db: Session = Depends(get_db)
):
    try:
        recipient = create_recipient_keys(db, recipient_id)

        return {
            "message": "Recipient registered successfully",
            "recipient_id": recipient.recipient_id
        }

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


@router.get("/{recipient_id}/public-key")
def retrieve_public_key(
    recipient_id: str,
    db: Session = Depends(get_db)
):
    try:
        public_key = get_recipient_public_key(db, recipient_id)

        public_key_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )

        return {
            "recipient_id": recipient_id,
            "public_key": public_key_pem.decode("utf-8")
        }

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
