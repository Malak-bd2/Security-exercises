import hashlib
import secrets
import hmac
import json
import os
import getpass


# ==============================
# Configuration
# ==============================

PASSWORD_FILE = "passwords.json"
MANIFEST_FILE = "file_manifest.json"
ITERATIONS = 600000
CHUNK_SIZE = 4096


# ==============================
# Helper functions
# ==============================

def load_json(filename, default):
    """Load JSON data, or return a default value if the file does not exist."""
    if not os.path.exists(filename):
        return default

    try:
        with open(filename, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        print("Error: Could not read the JSON file.")
        return default


def save_json(filename, data):
    """Save data in JSON format."""
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


# ==============================
# Option 1: Register a password
# ==============================

def register_password():
    print("\n--- Register a Password ---")

    password = getpass.getpass("Enter a test password: ")
    confirmation = getpass.getpass("Confirm your password: ")

    if not password:
        print("Error: Password cannot be empty.")
        return

    if password != confirmation:
        print("Error: Passwords do not match.")
        return

    # Generate a unique random salt
    salt = secrets.token_bytes(16)

    # Derive the password hash using PBKDF2-HMAC-SHA256
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        ITERATIONS
    )

    # Store only the salt, hash, and iteration count
    password_data = {
        "salt": salt.hex(),
        "password_hash": password_hash.hex(),
        "iterations": ITERATIONS
    }

    save_json(PASSWORD_FILE, password_data)

    print("Password registered successfully!")
    print("The original password was not stored.")


# ==============================
# Option 2: Verify a password
# ==============================

def verify_password():
    print("\n--- Verify a Password ---")

    password_data = load_json(PASSWORD_FILE, None)

    if password_data is None:
        print("Error: No password record found. Register a password first.")
        return

    try:
        salt = bytes.fromhex(password_data["salt"])
        stored_hash = password_data["password_hash"]
        iterations = password_data["iterations"]
    except (KeyError, TypeError, ValueError):
        print("Error: Invalid password record.")
        return

    password = getpass.getpass("Enter your test password: ")

    # Derive a new hash using the saved parameters
    new_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations
    )

    # Compare hashes securely
    if hmac.compare_digest(new_hash.hex(), stored_hash):
        print("Password verified successfully!")
    else:
        print("Incorrect password!")


# ==============================
# Option 3: Calculate file hash
# ==============================

def calculate_file_hash(file_path):
    """Calculate SHA-256 by reading the file in chunks."""
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        while True:
            chunk = file.read(CHUNK_SIZE)

            if not chunk:
                break

            sha256.update(chunk)

    return sha256.hexdigest()


def calculate_and_save_file_hash():
    print("\n--- Calculate File Hash ---")

    file_path = input("Enter the test file path: ").strip()
    #
    print("Python is searching in:", os.getcwd())
    print("File exists here:", os.path.exists("test_file.txt"))
    #
    file_path = os.path.abspath(file_path)

    if not os.path.isfile(file_path):
        print("Error: File not found.")
        return

    try:
        digest = calculate_file_hash(file_path)

        manifest = load_json(MANIFEST_FILE, [])

        if not isinstance(manifest, list):
            print("Error: Invalid file manifest.")
            return

        # Create a reference record
        record = {
            "filename": os.path.basename(file_path),
            "path": file_path,
            "sha256": digest
        }

        # Update an existing record or add a new one
        updated = False

        for index, item in enumerate(manifest):
            if item.get("path") == file_path:
                manifest[index] = record
                updated = True
                break

        if not updated:
            manifest.append(record)

        save_json(MANIFEST_FILE, manifest)

        print("File hash calculated and saved successfully!")
        print("SHA-256:", digest)

    except OSError:
        print("Error: Could not read the file.")


# ==============================
# Option 4: Verify file integrity
# ==============================

def verify_file_integrity():
    print("\n--- Verify File Integrity ---")

    file_path = input("Enter the test file path: ").strip()
    file_path = os.path.abspath(file_path)

    if not os.path.isfile(file_path):
        print("Error: File not found.")
        return

    manifest = load_json(MANIFEST_FILE, None)

    if manifest is None:
        print("Error: No file manifest found.")
        return

    if not isinstance(manifest, list):
        print("Error: Invalid file manifest.")
        return

    # Find the saved reference hash
    reference_hash = None

    for record in manifest:
        if record.get("path") == file_path:
            reference_hash = record.get("sha256")
            break

    if reference_hash is None:
        print("Error: No reference hash found for this file.")
        print("Calculate the file hash first using option 3.")
        return

    try:
        current_hash = calculate_file_hash(file_path)

        print("Reference SHA-256:", reference_hash)
        print("Current SHA-256:  ", current_hash)

        if hmac.compare_digest(current_hash, reference_hash):
            print("Result: File is unchanged.")
        else:
            print("WARNING: File has been modified!")

    except OSError:
        print("Error: Could not read the file.")


# ==============================
# Option 5: Demonstrate avalanche effect
# ==============================

def demonstrate_avalanche_effect():
    print("\n--- Avalanche Effect Demonstration ---")

    message1 = "HELLO"
    message2 = "HELL0"

    # Calculate SHA-256 hashes
    hash1 = hashlib.sha256(message1.encode("utf-8")).digest()
    hash2 = hashlib.sha256(message2.encode("utf-8")).digest()

    # Count the different bits using XOR
    different_bits = int.from_bytes(
        hash1, "big"
    ) ^ int.from_bytes(
        hash2, "big"
    )

    bit_count = different_bits.bit_count()

    print("Message 1:", message1)
    print("Message 2:", message2)

    print("\nSHA-256 of message 1:", hash1.hex())
    print("SHA-256 of message 2:", hash2.hex())

    print("\nNumber of different bits:", bit_count)
    print("Total number of bits: 256")

    print("Percentage of different bits:",
          round((bit_count / 256) * 100, 2), "%")


# ==============================
# Main menu
# ==============================

def main():
    while True:
        print("\n==========================================")
        print(" Secure Password and File Integrity Manager")
        print("==========================================")
        print("1. Register a password")
        print("2. Verify a password")
        print("3. Calculate file hash")
        print("4. Verify file integrity")
        print("5. Demonstrate avalanche effect")
        print("0. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            register_password()

        elif choice == "2":
            verify_password()

        elif choice == "3":
            calculate_and_save_file_hash()

        elif choice == "4":
            verify_file_integrity()

        elif choice == "5":
            demonstrate_avalanche_effect()

        elif choice == "0":
            print("Exiting the application. Goodbye!")
            break

        else:
            print("Invalid choice. Please enter a number from 0 to 5.")


# Start the application
if __name__ == "__main__":
    main()
