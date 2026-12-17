
from sqlalchemy import Column, Integer, String, LargeBinary
from backend.database.database import Base


class RecipientKey(Base):
    __tablename__ = "recipient_keys"

    id = Column(Integer, primary_key=True, index=True)

    recipient_id = Column(
        String,
        unique=True,
        nullable=False,
        index=True
    )

    private_key = Column(
        LargeBinary,
        nullable=False
    )

    public_key = Column(
        LargeBinary,
        nullable=False
    )


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    username = Column(
        String,
        unique=True,
        nullable=False,
        index=True
    )

    password_ciphertext = Column(
        LargeBinary,
        nullable=False
    )

    password_nonce = Column(
    LargeBinary,
    nullable=False
)

    password_sender_public_key = Column(
    LargeBinary,
    nullable=False
)

    phone_number = Column(
        String,
        nullable=False
    )

    email = Column(
        String,
        nullable=False
    )

    job_role = Column(
        String,
        nullable=False
    )

    user_type = Column(
        String,
        nullable=False
    )

    authentication_token_hash = Column(
        String,
        nullable=False
    )
