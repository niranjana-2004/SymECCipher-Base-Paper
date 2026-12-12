
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def encrypt_data(plaintext, shared_key):
    """
    Encrypt plaintext using AES-256-GCM.

    The ECDH shared secret is used as the 256-bit AES key.
    """

    if len(shared_key) != 32:
        raise ValueError("AES-256 requires a 32-byte key.")

    # Generate a unique 12-byte nonce
    nonce = os.urandom(12)

    # Initialize AES-GCM with the shared key
    aes = AESGCM(shared_key)

    # Encrypt the plaintext
    ciphertext = aes.encrypt(
        nonce,
        plaintext.encode("utf-8"),
        None
    )

    return nonce, ciphertext


def decrypt_data(ciphertext, nonce, shared_key):
    """
    Decrypt AES-256-GCM ciphertext using the shared key.
    """

    if len(shared_key) != 32:
        raise ValueError("AES-256 requires a 32-byte key.")

    aes = AESGCM(shared_key)

    plaintext = aes.decrypt(
        nonce,
        ciphertext,
        None
    )

    return plaintext.decode("utf-8")
