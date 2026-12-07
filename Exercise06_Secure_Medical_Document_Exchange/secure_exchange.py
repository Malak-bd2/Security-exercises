# -------------------- IMPORTS -------------------------------

import os
import json
import base64
from getpass import getpass

from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from cryptography.exceptions import InvalidSignature, InvalidTag


# -------------------- FILE PATHS ----------------------------

# Folder where RSA keys will be stored.
KEYS_FOLDER = "keys"

# Original fictitious medical document.
DOCUMENT_FILE = "medical_report.txt"

# JSON file containing the encrypted medical document.
PACKAGE_FILE = "medical_package.json"

# File where Bob will save the recovered document.
DECRYPTED_FILE = "decrypted_medical_report.txt"


# ============================================================
# PART 1: RSA KEY GENERATION
# ============================================================

def generate_rsa_key_pair(name):

    print(f"\nGenerating RSA keys for Dr. {name.capitalize()}...")

    # Generate an RSA private key.
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    # Derive the corresponding public key.
    public_key = private_key.public_key()

    # Ask for a password to encrypt the private key on disk.
    password = getpass(
        f"Create a password for {name.capitalize()}'s private key: "
    )

    if not password:
        raise ValueError("The private-key password cannot be empty.")

    # Convert the private key into PEM format.
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.BestAvailableEncryption(
            password.encode("utf-8")
        )
    )

    # Convert the public key into PEM format.
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    # Create the keys folder if it does not already exist.
    os.makedirs(KEYS_FOLDER, exist_ok=True)

    # Save the encrypted private key.
    with open(f"{KEYS_FOLDER}/{name}_private.pem", "wb") as file:
        file.write(private_pem)

    # Save the public key separately.
    with open(f"{KEYS_FOLDER}/{name}_public.pem", "wb") as file:
        file.write(public_pem)

    print(f"{name.capitalize()}'s RSA key pair generated successfully.")

    # Return both keys so the program can use them.
    return private_key, public_key


# ============================================================
# PART 2: LOAD PUBLIC KEYS
# ============================================================

def load_public_key(name):

    # Read the public key from its PEM file.
    with open(f"{KEYS_FOLDER}/{name}_public.pem", "rb") as file:
        public_key = serialization.load_pem_public_key(file.read())

    return public_key


# ============================================================
# PART 3: READ THE MEDICAL DOCUMENT
# ============================================================

def load_medical_document():

    # Read the document as bytes.
    with open(DOCUMENT_FILE, "rb") as file:
        document = file.read()

    print("\n[2] Original medical document loaded.")

    return document


# ============================================================
# PART 4: DIGITAL SIGNATURE - RSA-PSS
# ============================================================

def sign_document(document, alice_private_key):

    signature = alice_private_key.sign(
        document,

        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),

        hashes.SHA256()
    )

    print("[3] Digital signature created by Dr. Alice.")

    return signature


# ============================================================
# PART 5: HYBRID ENCRYPTION
# ============================================================

def encrypt_document(document, bob_public_key):

    aes_key = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)

    aesgcm = AESGCM(aes_key)

    encrypted_data = aesgcm.encrypt(
        nonce,
        document,
        None
    )

    # Separate the ciphertext and authentication tag.
    ciphertext = encrypted_data[:-16]
    authentication_tag = encrypted_data[-16:]

    print("[4] Document encrypted with AES-256-GCM.")

    wrapped_aes_key = bob_public_key.encrypt(
        aes_key,

        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    print("[5] AES key encrypted with Dr. Bob's RSA public key.")

    # Return the encrypted information.
    return ciphertext, nonce, authentication_tag, wrapped_aes_key,aes_key


# ============================================================
# PART 6: PACKAGE CREATION
# ============================================================

def create_secure_package(
    ciphertext,
    nonce,
    authentication_tag,
    wrapped_aes_key,
    signature
):

    package = {

        "ciphertext": base64.b64encode(ciphertext).decode("utf-8"),

        "nonce": base64.b64encode(nonce).decode("utf-8"),

        "authentication_tag": base64.b64encode(
            authentication_tag
        ).decode("utf-8"),

        "wrapped_aes_key": base64.b64encode(
            wrapped_aes_key
        ).decode("utf-8"),

        "digital_signature": base64.b64encode(
            signature
        ).decode("utf-8")
    }

    # Save the encrypted package as a JSON file.
    with open(PACKAGE_FILE, "w") as file:
        json.dump(package, file, indent=4)

    print(f"[6] Secure package saved: {PACKAGE_FILE}")


# ============================================================
# PART 7: BOB RECEIVES AND DECRYPTS THE DOCUMENT
# ============================================================

def receive_and_decrypt(bob_private_key):

    print("\n--- Recipient side: Dr. Bob ---")

    # Read the encrypted package.
    with open(PACKAGE_FILE, "r") as file:
        package = json.load(file)

    # Decode Base64 fields back into binary data.
    ciphertext = base64.b64decode(package["ciphertext"])

    nonce = base64.b64decode(package["nonce"])

    authentication_tag = base64.b64decode(
        package["authentication_tag"]
    )

    wrapped_aes_key = base64.b64decode(
        package["wrapped_aes_key"]
    )

    signature = base64.b64decode(
        package["digital_signature"]
    )



    aes_key = bob_private_key.decrypt(
        wrapped_aes_key,

        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    print("AES key recovered successfully.")


    aesgcm = AESGCM(aes_key)

    encrypted_data = ciphertext + authentication_tag

    document = aesgcm.decrypt(
        nonce,
        encrypted_data,
        None
    )

    print("Document decrypted successfully.")

    # Save the recovered document to disk.
    with open(DECRYPTED_FILE, "wb") as file:
        file.write(document)

    # Return the recovered document and signature.
    return document, signature


# ============================================================
# PART 8: DIGITAL SIGNATURE VERIFICATION
# ============================================================

def verify_signature(document, signature, alice_public_key):

    # Bob verifies Alice's signature using Alice's PUBLIC key.
    #
    # If the signature is valid, the document matches
    # the document Alice originally signed.
    #
    # If the document or signature has been modified,
    # InvalidSignature will be raised.

    try:

        alice_public_key.verify(
            signature,
            document,

            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),

            hashes.SHA256()
        )

        print("Signature verification: VALID")
        print("The document is authentic and has not been modified.")

        return True

    except InvalidSignature:

        print("Signature verification: INVALID")
        print("The document may have been modified or the signature is invalid.")

        return False


# ============================================================
# PART 9: TAMPERING TESTS
# ============================================================

def demonstrate_tampering(
    ciphertext,
    nonce,
    authentication_tag,
    aes_key,
    document,
    signature,
    alice_public_key
):

    print("\n--- TAMPERING TESTS ---")

    # --------------------------------------------------------
    # TEST 1: Modify one byte of the encrypted payload.
    # --------------------------------------------------------

    print("\nTest 1: Modifying the encrypted payload...")

    # Create a copy so the original ciphertext remains unchanged.
    tampered_ciphertext = bytearray(ciphertext)

    # Flip one bit in the first byte.
    tampered_ciphertext[0] ^= 1

    try:

        # Attempt authenticated decryption with modified ciphertext.
        AESGCM(aes_key).decrypt(
            nonce,
            bytes(tampered_ciphertext) + authentication_tag,
            None
        )

        print("WARNING: Tampering was not detected.")

    except InvalidTag:

        print("SUCCESS: AES-GCM detected the modification.")
        print("Authenticated decryption FAILED as expected.")

    # --------------------------------------------------------
    # TEST 2: Modify the recovered original document.
    # --------------------------------------------------------

    print("\nTest 2: Modifying the recovered document...")

    # Create a copy of the original recovered document.
    tampered_document = bytearray(document)

    # Change one byte in the document.
    tampered_document[0] ^= 1

    # Try to verify Alice's original signature
    # against the modified document.
    result = verify_signature(
        bytes(tampered_document),
        signature,
        alice_public_key
    )

    if not result:
        print("SUCCESS: Digital signature detected the modification.")


# ============================================================
# PART 10: MAIN PROGRAM
# ============================================================

def main():

    print("=" * 55)
    print("       SECURE MEDICAL DOCUMENT EXCHANGE")
    print("=" * 55)

    # PART A: Generate RSA key pairs for Alice and Bob.

    alice_private_key, alice_public_key = generate_rsa_key_pair("alice")

    bob_private_key, bob_public_key = generate_rsa_key_pair("bob")

    print("\n[1] Key pairs generated successfully.")

    # PART B: Load the public keys from their saved files.

    alice_public_key = load_public_key("alice")
    bob_public_key = load_public_key("bob")

    # PART C: Read the fictitious medical document.

    document = load_medical_document()

    # PART D: Alice creates a digital signature.

    signature = sign_document(
        document,
        alice_private_key
    )

    # PART E: Alice encrypts the document for Bob.

    ciphertext, nonce, authentication_tag, wrapped_aes_key, aes_key  = (
        encrypt_document(document, bob_public_key)
    )

    # PART F: Alice creates the secure JSON package.

    create_secure_package(
        ciphertext,
        nonce,
        authentication_tag,
        wrapped_aes_key,
        signature
    )

    # PART G: Bob receives the package and decrypts it.

    recovered_document, received_signature = receive_and_decrypt(
        bob_private_key
    )

    # PART H: Bob verifies Alice's digital signature.

    verify_signature(
        recovered_document,
        received_signature,
        alice_public_key
    )

    # PART I: Demonstrate detection of malicious modifications.

    demonstrate_tampering(
        ciphertext,
        nonce,
        authentication_tag,
        aes_key,
        recovered_document,
        received_signature,
        alice_public_key
    )


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    try:
        main()

    except FileNotFoundError as error:
        print(f"\nERROR: Required file not found: {error.filename}")

    except ValueError as error:
        print(f"\nERROR: {error}")

    except Exception as error:
        print(f"\nUnexpected error: {error}")
