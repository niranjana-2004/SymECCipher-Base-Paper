
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.database.database import Base
from backend.database.models import RecipientKey

from backend.services.ecc_service import (
    generate_ecc_key_pair,
    serialize_private_key,
    serialize_public_key
)


def test_recipient_key_storage():

    # Use a separate test database
    engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(bind=engine)

    TestSession = sessionmaker(bind=engine)
    db = TestSession()

    try:
        # Generate recipient's ECC key pair
        private_key, public_key = generate_ecc_key_pair()

        # Serialize keys
        private_pem = serialize_private_key(private_key)
        public_pem = serialize_public_key(public_key)

        # Create recipient record
        recipient = RecipientKey(
            recipient_id="bob",
            private_key=private_pem,
            public_key=public_pem
        )

        db.add(recipient)
        db.commit()

        # Retrieve recipient record
        saved_recipient = db.query(RecipientKey).filter_by(
            recipient_id="bob"
        ).first()

        assert saved_recipient is not None
        assert saved_recipient.private_key == private_pem
        assert saved_recipient.public_key == public_pem

        print("Recipient key pair stored successfully!")
        print("Recipient ID:", saved_recipient.recipient_id)

    finally:
        db.close()


if __name__ == "__main__":
    test_recipient_key_storage()
