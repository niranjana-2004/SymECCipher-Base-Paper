
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization
import hashlib

def generate_ecc_key_pair():
    """
    Generate an ECC private-public key pair.

    Curve: SECP256R1
    """

    # Generate the private key
    private_key = ec.generate_private_key(
        ec.SECP256R1()
    )

    # Derive the corresponding public key
    public_key = private_key.public_key()

    return private_key, public_key


def serialize_public_key(public_key):
    """
    Convert the public key into PEM format.
    """

    return public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )


def load_public_key(public_key_pem):
    """
    Load a public key from PEM format.
    """

    return serialization.load_pem_public_key(public_key_pem)


def derive_shared_secret(private_key, peer_public_key):
    """
    Derive an AES-256 key using ECDH and SHA-256.
    """

    shared_secret = private_key.exchange(
        ec.ECDH(),
        peer_public_key
    )

    aes_key = hashlib.sha256(shared_secret).digest()

    return aes_key


def serialize_private_key(private_key):
    """
    Convert an ECC private key into unencrypted PEM format.
    For local development only.
    """

    return private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )


def load_private_key(private_key_pem):
    """
    Load an ECC private key from PEM format.
    """

    return serialization.load_pem_private_key(
        private_key_pem,
        password=None
    )

