import json
import uuid
import os
from datetime import datetime, timezone
from pathlib import Path


# Project root / encrypted_storage
STORAGE_DIR = (
    Path(__file__).resolve().parents[2] / "encrypted_storage"
)


def store_encrypted_record(
    sender_id: str,
    recipient_id: str,
    ciphertext: bytes,
    nonce: bytes,
    sender_public_key_pem: str,
    patient_id: str | None = None
):
    """
    Store an encrypted record in local cloud storage.

    Only encrypted data and the information required
    for later decryption are stored.
    """

    STORAGE_DIR.mkdir(parents=True, exist_ok=True)

    record_id = str(uuid.uuid4())

    record = {
        "record_id": record_id,
        "patient_id": patient_id,
        "sender_id": sender_id,
        "recipient_id": recipient_id,
        "ciphertext": ciphertext.hex(),
        "nonce": nonce.hex(),
        "sender_public_key": sender_public_key_pem,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    file_path = STORAGE_DIR / f"{record_id}.json"
    temporary_path = STORAGE_DIR / f"{record_id}.tmp"

    with open(temporary_path, "w", encoding="utf-8") as file:
        json.dump(record, file, indent=4)

    os.replace(temporary_path, file_path)

    return record_id

def retrieve_encrypted_record(record_id: str):
    """
    Retrieve an encrypted record using its ID.
    """

    # Prevent user input from being used as a file path.
    try:
        validated_id = str(uuid.UUID(record_id))
    except ValueError:
        raise ValueError("Invalid record ID.")

    file_path = STORAGE_DIR / f"{validated_id}.json"

    if not file_path.exists():
        raise ValueError("Encrypted record not found.")

    with open(file_path, "r", encoding="utf-8") as file:
        record = json.load(file)

    return record


def retrieve_patient_records(patient_id: str):
    if not STORAGE_DIR.exists():
        return []

    patient_records = []

    for file_path in STORAGE_DIR.glob("*.json"):
        with open(file_path, "r", encoding="utf-8") as file:
            record = json.load(file)

        if record.get("patient_id") == patient_id:
            patient_records.append(record)

    return patient_records
