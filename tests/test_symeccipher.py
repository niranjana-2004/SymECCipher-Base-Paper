
from backend.services.ecc_service import generate_ecc_key_pair
from backend.services.symeccipher import (
    encrypt_with_symeccipher,
    decrypt_with_symeccipher
)
from cryptography.exceptions import InvalidTag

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

def test_tampered_ciphertext():

    # Generate Alice's ECC key pair
    alice_private_key, alice_public_key = generate_ecc_key_pair()

    # Generate Bob's ECC key pair
    bob_private_key, bob_public_key = generate_ecc_key_pair()

    original_text = "Confidential healthcare information"

    # Encrypt the message
    nonce, ciphertext = encrypt_with_symeccipher(
        original_text,
        alice_private_key,
        bob_public_key
    )

    # Modify one byte of the ciphertext
    tampered_ciphertext = bytearray(ciphertext)
    tampered_ciphertext[0] ^= 1
    tampered_ciphertext = bytes(tampered_ciphertext)

    # Attempt to decrypt the modified ciphertext
    try:
        decrypt_with_symeccipher(
            tampered_ciphertext,
            nonce,
            bob_private_key,
            alice_public_key
        )

        assert False, "Tampered ciphertext should not be accepted."

    except InvalidTag:
        print("Tampered ciphertext rejected successfully!")

def test_incorrect_nonce():

    # Generate ECC key pairs
    alice_private_key, alice_public_key = generate_ecc_key_pair()
    bob_private_key, bob_public_key = generate_ecc_key_pair()

    original_text = "Confidential healthcare information"

    # Encrypt the message
    nonce, ciphertext = encrypt_with_symeccipher(
        original_text,
        alice_private_key,
        bob_public_key
    )

    # Modify one byte of the nonce
    incorrect_nonce = bytearray(nonce)
    incorrect_nonce[0] ^= 1
    incorrect_nonce = bytes(incorrect_nonce)

    # Attempt decryption using the incorrect nonce
    try:
        decrypt_with_symeccipher(
            ciphertext,
            incorrect_nonce,
            bob_private_key,
            alice_public_key
        )

        assert False, "Incorrect nonce should not be accepted."

    except InvalidTag:
        print("Incorrect nonce rejected successfully!")

if __name__ == "__main__":
    test_symeccipher_workflow()
    test_tampered_ciphertext()
    test_incorrect_nonce()

