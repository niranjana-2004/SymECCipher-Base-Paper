
from backend.services.ecc_service import generate_ecc_key_pair
from backend.services.symeccipher import (
    encrypt_with_symeccipher,
    decrypt_with_symeccipher
)


def test_symeccipher_workflow():

    # Step 1: Sender (Alice) generates an ECC key pair.
    alice_private_key, alice_public_key = generate_ecc_key_pair()

    # Step 2: Recipient (Bob) generates an ECC key pair.
    bob_private_key, bob_public_key = generate_ecc_key_pair()

    # Original message
    original_text = "Confidential healthcare information"

    print("\nOriginal message:", original_text)

    # Step 3: Alice encrypts the message for Bob.
    nonce, ciphertext = encrypt_with_symeccipher(
        original_text,
        alice_private_key,
        bob_public_key
    )

    print("\nEncrypted ciphertext:", ciphertext.hex())

    # Step 4: Bob decrypts the received ciphertext.
    decrypted_text = decrypt_with_symeccipher(
        ciphertext,
        nonce,
        bob_private_key,
        alice_public_key
    )

    print("\nDecrypted message:", decrypted_text)

    # Step 5: Verify that the original and decrypted messages match.
    assert original_text == decrypted_text

    print("\nSymECCipher workflow executed successfully!")


if __name__ == "__main__":
    test_symeccipher_workflow()
