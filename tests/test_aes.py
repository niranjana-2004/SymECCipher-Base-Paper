
from backend.services.ecc_service import (
    generate_ecc_key_pair,
    derive_shared_secret
)

from backend.services.aes_service import (
    encrypt_data,
    decrypt_data
)


def test_aes_encryption_decryption():

    # Generate Alice's ECC key pair
    alice_private, alice_public = generate_ecc_key_pair()

    # Generate Bob's ECC key pair
    bob_private, bob_public = generate_ecc_key_pair()

    # Derive the shared secret using ECDH
    shared_key = derive_shared_secret(
        alice_private,
        bob_public
    )

    # Original plaintext
    original_text = "Confidential healthcare information"

    # Encrypt the plaintext
    nonce, ciphertext = encrypt_data(
        original_text,
        shared_key
    )

    print("Original text:", original_text)
    print("Encrypted data:", ciphertext.hex())

    # Decrypt the ciphertext
    decrypted_text = decrypt_data(
        ciphertext,
        nonce,
        shared_key
    )

    print("Decrypted text:", decrypted_text)

    # Verify that the original and decrypted text match
    assert original_text == decrypted_text

    print("AES-256 encryption and decryption successful!")


if __name__ == "__main__":
    test_aes_encryption_decryption()
