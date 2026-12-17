import json
import uuid

import pytest

from backend.services import cloud_storage_service


def test_store_and_retrieve_encrypted_record(tmp_path, monkeypatch):
    # Use a temporary folder so the real storage remains untouched.
    monkeypatch.setattr(
        cloud_storage_service,
        "STORAGE_DIR",
        tmp_path
    )

    recipient_id = "bob"
    ciphertext = b"encrypted-data"
    nonce = b"123456789012"
    sender_public_key = "sample-public-key"

    record_id = cloud_storage_service.store_encrypted_record(
        recipient_id,
        ciphertext,
        nonce,
        sender_public_key
    )

    # Confirm that the ID is a valid UUID.
    uuid.UUID(record_id)

    # Retrieve the stored record.
    record = cloud_storage_service.retrieve_encrypted_record(
        record_id
    )

    assert record["record_id"] == record_id
    assert record["recipient_id"] == recipient_id
    assert bytes.fromhex(record["ciphertext"]) == ciphertext
    assert bytes.fromhex(record["nonce"]) == nonce
    assert record["sender_public_key"] == sender_public_key

    # Confirm that plaintext and private keys are not stored.
    assert "plaintext" not in record
    assert "private_key" not in record


def test_retrieve_nonexistent_record(tmp_path, monkeypatch):
    monkeypatch.setattr(
        cloud_storage_service,
        "STORAGE_DIR",
        tmp_path
    )

    with pytest.raises(ValueError, match="Encrypted record not found"):
        cloud_storage_service.retrieve_encrypted_record(
            str(uuid.uuid4())
        )


def test_invalid_record_id(tmp_path, monkeypatch):
    monkeypatch.setattr(
        cloud_storage_service,
        "STORAGE_DIR",
        tmp_path
    )

    with pytest.raises(ValueError, match="Invalid record ID"):
        cloud_storage_service.retrieve_encrypted_record(
            "../private"
        )