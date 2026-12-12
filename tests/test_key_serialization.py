
from backend.services.ecc_service import (
    generate_ecc_key_pair,
    serialize_private_key,
    serialize_public_key,
    load_private_key,
    load_public_key
)


def test_key_serialization():

    # Generate an ECC key pair
    private_key, public_key = generate_ecc_key_pair()

    # Serialize both keys
    private_pem = serialize_private_key(private_key)
    public_pem = serialize_public_key(public_key)

    # Load both keys
    loaded_private_key = load_private_key(private_pem)
    loaded_public_key = load_public_key(public_pem)

    # Verify that the keys match
    assert (
        loaded_private_key.public_key().public_numbers()
        == loaded_public_key.public_numbers()
    )

    print("ECC private and public key serialization successful!")


if __name__ == "__main__":
    test_key_serialization()
