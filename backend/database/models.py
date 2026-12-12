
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
