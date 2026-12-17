from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.main import app
from backend.database.database import Base, get_db
from backend.services import cloud_storage_service


# Create an isolated in-memory database for testing.
TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_complete_encryption_api_workflow(tmp_path, monkeypatch):

    # Create fresh database tables.
    Base.metadata.create_all(bind=test_engine)

    # Use temporary encrypted storage.
    monkeypatch.setattr(
        cloud_storage_service,
        "STORAGE_DIR",
        tmp_path
    )

    # Override the application's database dependency.
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as client:

            # 1. Register recipient Bob.
            register_response = client.post(
                "/recipients/bob/register"
            )

            assert register_response.status_code == 200

            # 2. Encrypt a message for Bob.
            original_message = "Confidential healthcare information"

            encrypt_response = client.post(
                "/encrypt",
                json={
                    "recipient_id": "bob",
                    "plaintext": original_message
                }
            )

            assert encrypt_response.status_code == 200

            encrypted_data = encrypt_response.json()
            record_id = encrypted_data["record_id"]

            assert record_id

            # 3. Retrieve the encrypted record.
            retrieve_response = client.get(
                f"/records/{record_id}"
            )

            assert retrieve_response.status_code == 200

            stored_record = retrieve_response.json()["record"]

            assert stored_record["record_id"] == record_id
            assert stored_record["recipient_id"] == "bob"
            assert stored_record["ciphertext"] == encrypted_data["ciphertext"]

            # 4. Decrypt directly from stored record.
            decrypt_response = client.post(
                f"/records/{record_id}/decrypt"
            )

            assert decrypt_response.status_code == 200

            # 5. Verify that the original message is recovered.
            decrypted_data = decrypt_response.json()

            assert decrypted_data["plaintext"] == original_message

    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=test_engine)

def test_decrypt_rejects_tampered_ciphertext():
    Base.metadata.create_all(bind=test_engine)

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as client:
            # Register Bob.
            register_response = client.post(
                "/recipients/bob/register"
            )
            assert register_response.status_code == 200

            # Encrypt a message for Bob.
            encrypt_response = client.post(
                "/encrypt",
                json={
                    "recipient_id": "bob",
                    "plaintext": "Confidential information"
                }
            )
            assert encrypt_response.status_code == 200

            encrypted_data = encrypt_response.json()

            # Modify the ciphertext.
            ciphertext = encrypted_data["ciphertext"]
            tampered_ciphertext = (
                ("0" if ciphertext[0] != "0" else "1")
                + ciphertext[1:]
            )

            # Attempt decryption with modified ciphertext.
            decrypt_response = client.post(
                "/decrypt",
                json={
                    "recipient_id": "bob",
                    "ciphertext": tampered_ciphertext,
                    "nonce": encrypted_data["nonce"],
                    "sender_public_key": encrypted_data["sender_public_key"]
                }
            )

            assert decrypt_response.status_code == 400

    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=test_engine)