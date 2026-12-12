
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from cryptography.hazmat.primitives import serialization

from backend.database.database import get_db
from backend.schemas import EncryptRequest, EncryptResponse

from backend.services.ecc_service import generate_ecc_key_pair
from backend.services.key_management_service import (
    get_recipient_public_key
)
from backend.services.symeccipher import encrypt_with_symeccipher
from backend.services.key_management_service import (
    get_recipient_public_key,
    get_recipient_private_key
)
from backend.services.ecc_service import load_public_key
from backend.services.symeccipher import decrypt_with_symeccipher
from backend.schemas import DecryptRequest, DecryptResponse

router = APIRouter(
    tags=["Encryption"]
)


@router.post("/encrypt", response_model=EncryptResponse)
def encrypt_endpoint(
    request: EncryptRequest,
    db: Session = Depends(get_db)
):
    try:
        # Step 1: Retrieve recipient's public key.
        recipient_public_key = get_recipient_public_key(
            db,
            request.recipient_id
        )

        # Step 2: Generate sender's ECC key pair.
        sender_private_key, sender_public_key = (
            generate_ecc_key_pair()
        )

        # Step 3: Encrypt the plaintext using SymECCipher.
        nonce, ciphertext = encrypt_with_symeccipher(
            request.plaintext,
            sender_private_key,
            recipient_public_key
        )

        # Step 4: Serialize sender's public key.
        sender_public_key_pem = sender_public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )

        # Step 5: Return encrypted information.
        return EncryptResponse(
            ciphertext=ciphertext.hex(),
            nonce=nonce.hex(),
            sender_public_key=sender_public_key_pem.decode("utf-8")
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


@router.post("/decrypt", response_model=DecryptResponse)
def decrypt_endpoint(
    request: DecryptRequest,
    db: Session = Depends(get_db)
):
    try:
        # Step 1: Retrieve the recipient's private key.
        recipient_private_key = get_recipient_private_key(
            db,
            request.recipient_id
        )

        # Step 2: Load the sender's public key.
        sender_public_key = load_public_key(
            request.sender_public_key.encode("utf-8")
        )

        # Step 3: Convert hexadecimal values back to bytes.
        ciphertext = bytes.fromhex(request.ciphertext)
        nonce = bytes.fromhex(request.nonce)

        # Step 4: Decrypt using the SymECCipher workflow.
        plaintext = decrypt_with_symeccipher(
            ciphertext,
            nonce,
            recipient_private_key,
            sender_public_key
        )

        # Step 5: Return the original plaintext.
        return DecryptResponse(plaintext=plaintext)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
