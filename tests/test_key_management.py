
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.database.database import Base
from backend.services.key_management_service import (create_recipient_keys,get_recipient_public_key,get_recipient_private_key
)

def test_key_management():

    # Create an in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)

    TestSession = sessionmaker(bind=engine)
    db = TestSession()

    try:
        # Create keys for Bob
        recipient = create_recipient_keys(db, "bob")

        assert recipient.recipient_id == "bob"
        print("Recipient keys created successfully!")

        # Retrieve Bob's public key
        public_key = get_recipient_public_key(db, "bob")
        assert public_key is not None
        print("Recipient public key retrieved successfully!")

        # Retrieve Bob's private key
        private_key = get_recipient_private_key(db, "bob")
        assert private_key is not None
        print("Recipient private key retrieved successfully!")

        # Verify that both keys belong to the same pair
        assert (
            private_key.public_key().public_numbers()
            == public_key.public_numbers()
        )
        print("Public and private keys match!")

        # Check duplicate recipient prevention
        try:
            create_recipient_keys(db, "bob")
            assert False, "Duplicate recipient should not be allowed."
        except ValueError as error:
            assert str(error) == "Recipient already exists."
            print("Duplicate recipient prevention successful!")

    finally:
        db.close()


if __name__ == "__main__":
    test_key_management()
    print("\nAll key management tests passed!")
