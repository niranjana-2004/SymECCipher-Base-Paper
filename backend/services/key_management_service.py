
from sqlalchemy.orm import Session

from backend.database.models import RecipientKey
from backend.services.ecc_service import (
    generate_ecc_key_pair,
    serialize_private_key,
    serialize_public_key,
    load_private_key,
    load_public_key
)


def create_recipient_keys(db: Session, recipient_id: str):
    """
    Generate and store an ECC key pair for a new recipient.
    """

    existing_recipient = db.query(RecipientKey).filter_by(
        recipient_id=recipient_id
    ).first()

    if existing_recipient:
        raise ValueError("Recipient already exists.")

    private_key, public_key = generate_ecc_key_pair()

    recipient = RecipientKey(
        recipient_id=recipient_id,
        private_key=serialize_private_key(private_key),
        public_key=serialize_public_key(public_key)
    )

    db.add(recipient)
    db.commit()
    db.refresh(recipient)

    return recipient


def get_recipient_public_key(db: Session, recipient_id: str):
    """
    Retrieve a recipient's public key.
    """

    recipient = db.query(RecipientKey).filter_by(
        recipient_id=recipient_id
    ).first()

    if not recipient:
        raise ValueError("Recipient not found.")

    return load_public_key(recipient.public_key)


def get_recipient_private_key(db: Session, recipient_id: str):
    """
    Retrieve a recipient's private key.
    """

    recipient = db.query(RecipientKey).filter_by(
        recipient_id=recipient_id
    ).first()

    if not recipient:
        raise ValueError("Recipient not found.")

    return load_private_key(recipient.private_key)
