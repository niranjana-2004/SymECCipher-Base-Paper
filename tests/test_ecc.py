
from backend.services.ecc_service import (
    generate_ecc_key_pair,
    serialize_public_key,
    load_public_key
)
from backend.services.ecc_service import derive_shared_secret

def test_ecc_key_generation():
    private_key, public_key = generate_ecc_key_pair()

    assert private_key is not None
    assert public_key is not None

    # Convert public key to PEM
    public_key_pem = serialize_public_key(public_key)

    # Load the public key again
    loaded_public_key = load_public_key(public_key_pem)

    assert loaded_public_key.public_numbers() == public_key.public_numbers()

    print("ECC key generation successful!")
    print("Public key:")
    print(public_key_pem.decode())


if __name__ == "__main__":
    test_ecc_key_generation()


def test_ecdh_shared_secret():

    # Alice generates her ECC key pair
    alice_private, alice_public = generate_ecc_key_pair()

    # Bob generates his ECC key pair
    bob_private, bob_public = generate_ecc_key_pair()

    # Alice derives the shared secret using Bob's public key
    alice_secret = derive_shared_secret(
        alice_private,
        bob_public
    )

    # Bob derives the shared secret using Alice's public key
    bob_secret = derive_shared_secret(
        bob_private,
        alice_public
    )

    # Both parties must obtain the same shared secret
    assert alice_secret == bob_secret

    print("ECDH shared secret generation successful!")
    print("Both parties generated the same shared secret.")
    print("Shared secret length:", len(alice_secret), "bytes")


if __name__ == "__main__":
    test_ecc_key_generation()
    test_ecdh_shared_secret()
