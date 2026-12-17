
import hashlib
import hmac
import json

from sqlalchemy.orm import Session
from cryptography.hazmat.primitives import serialization

from backend.database.models import User

from backend.services.ecc_service import generate_ecc_key_pair

from backend.services.key_management_service import (
    create_recipient_keys,
    get_recipient_public_key
)

from backend.services.symeccipher import encrypt_with_symeccipher


def generate_authentication_hash(username: str, password: str):
    """
    Generate the SHA-256 authentication hash
    for the username and password combination.
    """

    user_credentials = json.dumps(
        [username, password],
        separators=(",", ":")
    )

    return hashlib.sha256(
        user_credentials.encode("utf-8")
    ).hexdigest()


def register_user(db: Session, user_data):
    """
    Register a new user using the SymECCipher model.

    1. Check whether the username already exists.
    2. Generate recipient ECC keys.
    3. Encrypt username and password using SymECCipher.
    4. Generate the authentication hash.
    5. Store user information.
    """

    existing_user = db.query(User).filter_by(
        username=user_data.username
    ).first()

    if existing_user:
        raise ValueError("Username already exists.")

    # Generate recipient ECC key pair for the user.
    create_recipient_keys(
        db,
        user_data.username
    )

    # Retrieve the user's public key.
    recipient_public_key = get_recipient_public_key(
        db,
        user_data.username
    )

    # Generate sender ECC key pair.
    sender_private_key, sender_public_key = (
        generate_ecc_key_pair()
    )

    # Prepare credentials for encryption.
    credentials = json.dumps({
        "username": user_data.username,
        "password": user_data.password
    })

    # Encrypt credentials using SymECCipher.
    nonce, ciphertext = encrypt_with_symeccipher(
        credentials,
        sender_private_key,
        recipient_public_key
    )

    # Serialize sender's public key.
    sender_public_key_pem = sender_public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    # Generate authentication hash.
    authentication_hash = generate_authentication_hash(
        user_data.username,
        user_data.password
    )

    # Create user record.
    user = User(
        username=user_data.username,
        password_ciphertext=ciphertext,
        password_nonce=nonce,
        password_sender_public_key=sender_public_key_pem,
        phone_number=user_data.phone_number,
        email=user_data.email,
        job_role=user_data.job_role,
        user_type=user_data.user_type,
        authentication_token_hash=authentication_hash
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def authenticate_user(
    db: Session,
    username: str,
    password: str
):
    """
    Authenticate a user using the hashed authentication token.

    1. Retrieve the stored authentication hash.
    2. Compute the hash from submitted credentials.
    3. Compare both hashes.
    4. Grant or deny access.
    """

    user = db.query(User).filter_by(
        username=username
    ).first()

    if not user:
        raise ValueError("Invalid username or password.")

    # Compute authentication hash.
    authentication_hash = generate_authentication_hash(
        username,
        password
    )

    # Compare computed hash with stored hash.
    if not hmac.compare_digest(
        authentication_hash,
        user.authentication_token_hash
    ):
        raise ValueError("Invalid username or password.")

    return user
