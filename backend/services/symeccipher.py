
from backend.services.ecc_service import derive_shared_secret
from backend.services.aes_service import encrypt_data, decrypt_data


def encrypt_with_symeccipher(
    plaintext,
    sender_private_key,
    recipient_public_key
):
    """
    Encrypt data using the SymECCipher workflow.

    1. Derive a shared secret using ECDH.
    2. Encrypt the plaintext using AES-256.
    """

    # Step 1: Derive the shared secret using sender's private key
    # and recipient's public key.
    shared_key = derive_shared_secret(
        sender_private_key,
        recipient_public_key
    )

    # Step 2: Encrypt the plaintext using AES.
    nonce, ciphertext = encrypt_data(
        plaintext,
        shared_key
    )

    return nonce, ciphertext


def decrypt_with_symeccipher(
    ciphertext,
    nonce,
    recipient_private_key,
    sender_public_key
):
    """
    Decrypt data using the SymECCipher workflow.

    1. Derive the same shared secret using ECDH.
    2. Decrypt the ciphertext using AES-256.
    """

    # Step 1: Derive the shared secret using recipient's private key
    # and sender's public key.
    shared_key = derive_shared_secret(
        recipient_private_key,
        sender_public_key
    )

    # Step 2: Decrypt the ciphertext using AES.
    plaintext = decrypt_data(
        ciphertext,
        nonce,
        shared_key
    )

    return plaintext
