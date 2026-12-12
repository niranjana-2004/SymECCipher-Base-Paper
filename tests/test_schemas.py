
from backend.schemas import (
    EncryptRequest,
    EncryptResponse,
    DecryptRequest,
    DecryptResponse
)


def test_encrypt_request():
    request = EncryptRequest(
        recipient_id="bob",
        plaintext="Confidential healthcare information"
    )

    assert request.recipient_id == "bob"
    assert request.plaintext == "Confidential healthcare information"

def test_encrypt_response():
    response = EncryptResponse(
        ciphertext="encrypted_data",
        nonce="sample_nonce",
        sender_public_key="sample_public_key"
    )
    assert response.ciphertext == "encrypted_data"


def test_decrypt_request():
    request = DecryptRequest(
        recipient_id="bob",
        ciphertext="encrypted_data",
        nonce="sample_nonce",
        sender_public_key="sample_public_key"
    )

    assert request.recipient_id == "bob"
    assert request.ciphertext == "encrypted_data"
    assert request.nonce == "sample_nonce"
    assert request.sender_public_key == "sample_public_key"


def test_decrypt_response():
    response = DecryptResponse(
        plaintext="Original information"
    )
    assert response.plaintext == "Original information"


if __name__ == "__main__":
    test_encrypt_request()
    test_encrypt_response()
    test_decrypt_request()
    test_decrypt_response()

    print("All schema tests passed!")
