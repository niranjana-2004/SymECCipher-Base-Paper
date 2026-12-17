from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidTag
from backend.database.database import get_db
from backend.schemas import (
    EncryptRequest,
    EncryptResponse,
    DecryptRequest,
    DecryptResponse,
    RecordDecryptRequest
)
from backend.services.cloud_storage_service import (
    store_encrypted_record,
    retrieve_encrypted_record,
    retrieve_patient_records
)

from backend.services.ecc_service import load_public_key

from backend.services.key_management_service import (
    get_recipient_public_key,
    get_recipient_private_key
)

from backend.services.symeccipher import (
    encrypt_with_symeccipher,
    decrypt_with_symeccipher
)
from backend.services.user_service import authenticate_user
router = APIRouter(
    tags=["Encryption"]
)

@router.post("/encrypt", response_model=EncryptResponse)
def encrypt_endpoint(
    request: EncryptRequest,
    db: Session = Depends(get_db)
):
    # Step 1: Authenticate the sender.
    try:
        sender = authenticate_user(
            db,
            request.sender_id,
            request.password
        )
    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid sender username or password."
        )

    try:
        # Step 2: Retrieve the sender's registered private key.
        sender_private_key = get_recipient_private_key(
            db,
            sender.username
        )

        # Step 3: Retrieve the recipient's registered public key.
        recipient_public_key = get_recipient_public_key(
            db,
            request.recipient_id
        )

        # Step 4: Retrieve the sender's registered public key.
        sender_public_key = get_recipient_public_key(
            db,
            sender.username
        )

        # Step 5: Encrypt using the ECDH shared key.
        nonce, ciphertext = encrypt_with_symeccipher(
            request.plaintext,
            sender_private_key,
            recipient_public_key
        )

        # Step 6: Serialize the sender's public key.
        sender_public_key_pem = sender_public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )

        sender_public_key_text = sender_public_key_pem.decode("utf-8")

        # Step 7: Store the encrypted record.
        record_id = store_encrypted_record(
            sender_id=sender.username,
            recipient_id=request.recipient_id,
            ciphertext=ciphertext,
            nonce=nonce,
            sender_public_key_pem=sender_public_key_text,
            patient_id=request.patient_id
        )

        return EncryptResponse(
            record_id=record_id,
            ciphertext=ciphertext.hex(),
            nonce=nonce.hex(),
            sender_public_key=sender_public_key_text
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

@router.post("/decrypt", response_model=DecryptResponse)
def decrypt_endpoint(request: DecryptRequest, db: Session = Depends(get_db)):

    # Step 1: Authenticate the recipient.
    try:
        user = authenticate_user(
            db,
            request.recipient_id,
            request.password
        )
    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid recipient username or password."
        )

    # Step 2: Decrypt the data.
    try:
        recipient_private_key = get_recipient_private_key(
            db,
            user.username
        )

        sender_public_key = load_public_key(
            request.sender_public_key.encode("utf-8")
        )

        ciphertext = bytes.fromhex(request.ciphertext)
        nonce = bytes.fromhex(request.nonce)

        plaintext = decrypt_with_symeccipher(
            ciphertext,
            nonce,
            recipient_private_key,
            sender_public_key
        )

        return DecryptResponse(plaintext=plaintext)

    except InvalidTag:
        raise HTTPException(
            status_code=400,
            detail="Decryption failed: encrypted data authentication failed."
        )

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

@router.post("/records/{record_id}")
def retrieve_record_endpoint(
    record_id: str,
    request: RecordDecryptRequest,
    db: Session = Depends(get_db)
):
    # Step 1: Authenticate the user.
    try:
        user = authenticate_user(
            db,
            request.username,
            request.password
        )
    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password."
        )

    # Step 2: Retrieve the encrypted record.
    try:
        record = retrieve_encrypted_record(record_id)

        # Step 3: Verify that the user is a participant.
        if user.username not in (
            record.get("sender_id"),
            record.get("recipient_id")
        ):
            raise HTTPException(
                status_code=403,
                detail="You are not authorized to access this record."
            )

        return {
            "message": "Encrypted record retrieved successfully.",
            "record": record
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


@router.post(
    "/records/{record_id}/decrypt",
    response_model=DecryptResponse
)
def decrypt_stored_record_endpoint(
    record_id: str,
    request: RecordDecryptRequest,
    db: Session = Depends(get_db)
):
    try:
        # Step 1: Verify the user's credentials.
        user = authenticate_user(
            db,
            request.username,
            request.password
        )

        # Step 2: Retrieve the encrypted record.
        record = retrieve_encrypted_record(record_id)

        # Step 3: Check whether the user is involved in this record.
        if user.username not in (
            record.get("sender_id"),
            record.get("recipient_id")
        ):
            raise HTTPException(
                status_code=403,
                detail="You are not authorized to access this record."
            )

        # Step 4: Retrieve the requester's private key.
        requester_private_key = get_recipient_private_key(
            db,
            user.username
        )

        # Step 5: Identify the other participant.
        if user.username == record["sender_id"]:
            peer_id = record["recipient_id"]

            # Sender needs the recipient's public key.
            peer_public_key = get_recipient_public_key(
                db,
                peer_id
            )

        else:
            # Recipient needs the sender's public key.
            peer_public_key = load_public_key(
                record["sender_public_key"].encode("utf-8")
            )

        # Step 6: Convert stored values into bytes.
        ciphertext = bytes.fromhex(record["ciphertext"])
        nonce = bytes.fromhex(record["nonce"])

        # Step 7: Derive the shared key and decrypt.
        plaintext = decrypt_with_symeccipher(
            ciphertext,
            nonce,
            requester_private_key,
            peer_public_key
        )

        return DecryptResponse(plaintext=plaintext)

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except InvalidTag:
        raise HTTPException(
            status_code=400,
            detail="Decryption failed: encrypted data authentication failed."
        )


@router.post("/records/patient")
def retrieve_patient_records_endpoint(
    request: RecordDecryptRequest,
    db: Session = Depends(get_db)
):
    # Step 1: Authenticate the patient.
    try:
        user = authenticate_user(
            db,
            request.username,
            request.password
        )
    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password."
        )

    # Step 2: Verify that the requester is a patient.
    if user.user_type != "Patient":
        raise HTTPException(
            status_code=403,
            detail="Only patients can access this endpoint."
        )

    # Step 3: Retrieve records associated with this patient.
    try:
        records = retrieve_patient_records(user.username)

        # Step 4: Return only records where the patient
        # is also an authorized participant.
        patient_records = [
            {
                "record_id": record["record_id"],
                "sender_id": record["sender_id"],
                "recipient_id": record["recipient_id"],
                "created_at": record["created_at"]
            }
            for record in records
            if user.username in (
                record.get("sender_id"),
                record.get("recipient_id")
            )
        ]

        return {
            "message": "Patient records retrieved successfully.",
            "total_records": len(patient_records),
            "records": patient_records
        }

    except (OSError, KeyError, ValueError):
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve patient records."
        )
