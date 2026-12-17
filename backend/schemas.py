
from typing import Literal
from pydantic import BaseModel, Field


# -------------------------------
# Existing Encryption Schemas
# -------------------------------


class EncryptRequest(BaseModel):
    sender_id: str = Field(
        ...,
        min_length=1,
        description="Username of the user sending the data."
    )

    password: str = Field(
        ...,
        min_length=1,
        description="Password of the user sending the data."
    )

    recipient_id: str = Field(
        ...,
        min_length=1,
        description="Username of the user receiving the data."
    )

    plaintext: str = Field(
        ...,
        min_length=1,
        description="The original text that needs to be encrypted."
    )

    patient_id: str | None = None


class EncryptResponse(BaseModel):
    record_id: str
    ciphertext: str
    nonce: str
    sender_public_key: str



class DecryptRequest(BaseModel):
    recipient_id: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)
    ciphertext: str
    nonce: str
    sender_public_key: str


class DecryptResponse(BaseModel):
    plaintext: str


# -------------------------------
# User Module Schemas
# -------------------------------

class UserRegistration(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)
    phone_number: str = Field(..., min_length=1)
    email: str = Field(..., min_length=1)
    job_role: str = Field(..., min_length=1)
    user_type: Literal["Patient", "Doctor"]


class UserLogin(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class RecordDecryptRequest(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)

class DoctorRecordsRequest(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)