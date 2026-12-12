
from pydantic import BaseModel, Field


class EncryptRequest(BaseModel):
    recipient_id: str = Field(
        ...,
        min_length=1,
        description="ID of the intended recipient."
    )

    plaintext: str = Field(
        ...,
        min_length=1,
        description="The original text that needs to be encrypted."
    )


class EncryptResponse(BaseModel):
    ciphertext: str
    nonce: str
    sender_public_key: str


class DecryptRequest(BaseModel):
    recipient_id: str
    ciphertext: str
    nonce: str
    sender_public_key: str


class DecryptResponse(BaseModel):
    plaintext: str
