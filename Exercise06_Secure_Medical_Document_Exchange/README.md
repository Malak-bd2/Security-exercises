
# Exercise 06: Secure Medical Document Exchange

## 1. Context and Problem Statement

A hospital needs to send a confidential medical document from Dr. Alice (the sender) to Dr. Bob (the recipient).

Sending medical documents as plain text or unprotected files could expose confidential information or allow attackers to modify their contents during transmission.

The objective of this exercise is to develop a Python application that simulates a secure medical document exchange.

The application uses cryptographic techniques to provide:

- **Confidentiality:** Prevent unauthorized people from reading the document.
- **Integrity:** Detect unauthorized modifications.
- **Authentication:** Verify the identity of the sender through a digital signature.

This project is an educational simulation. It does not connect to a real hospital system and uses only fictitious medical information.

## 2. Objectives

The main objectives are:

- Generate RSA key pairs for Dr. Alice and Dr. Bob.
- Digitally sign the original medical document using RSA-PSS.
- Encrypt the document using AES-256-GCM.
- Encrypt the AES key using RSA-OAEP.
- Allow Dr. Bob to decrypt the received document.
- Verify Alice's digital signature.
- Demonstrate the detection of unauthorized modifications through tampering tests.

## 3. Technologies and Cryptographic Algorithms

| Technology/Algorithm     | Purpose                                          |
| Python 3                 | Programming language                             |
| Cryptography library     | Cryptographic operations                         |
| RSA                      | Asymmetric cryptography and key management       |
| AES-256-GCM              | Document encryption and authenticated encryption |
| RSA-OAEP                 | Secure encryption of the AES key                 |
| RSA-PSS                  | Digital signature generation and verification    |
| SHA-256                  | Cryptographic hash function                      |
| JSON                     | Storage of the encrypted package                 |
| Base64                   | Encoding binary data for JSON storage            |

## 4. Implementation and Workflow

The application implements the following workflow:

### Step 1: RSA Key Generation

Two RSA key pairs are generated:
- Dr. Alice has a private key and a public key.
- Dr. Bob has a private key and a public key.

Private keys are password-protected when stored, while public keys are used for the required cryptographic operations.

### Step 2: Document Preparation

The application reads a fictitious medical report from `medical_report.txt`.

No real patient information is used.

### Step 3: Digital Signature

Dr. Alice signs the original medical document using:
- Her RSA private key.
- RSA-PSS padding.
- SHA-256.

The digital signature allows Dr. Bob to verify the document's authenticity and integrity.

### Step 4: Hybrid Encryption

The application generates a fresh random 256-bit AES key.

The original document is encrypted using AES-256-GCM with a fresh 96-bit nonce.

Then, the AES key is encrypted using:
- Dr. Bob's RSA public key.
- RSA-OAEP padding.
- SHA-256 and MGF1-SHA-256.

### Step 5: Secure Package Creation

The application stores the encrypted information in `medical_package.json`.

The package contains:
- Encrypted document (ciphertext).
- AES-GCM nonce.
- Authentication tag.
- Wrapped AES key.
- Dr. Alice's digital signature.

Binary information is encoded using Base64 to allow storage in JSON format.

The AES key is not stored or transmitted in plaintext.

### Step 6: Reception and Decryption

On the recipient side, Dr. Bob:
1. Loads the secure package.
2. Uses his private RSA key to recover the AES key.
3. Uses the recovered AES key to decrypt the medical document with AES-GCM.

### Step 7: Digital Signature Verification

After decryption, Dr. Bob verifies Alice's digital signature using her trusted public key.

The application reports whether the signature is valid or invalid.

### Step 8: Tampering Tests

Two tampering tests are performed:

**Test 1: Modifying the encrypted payload**

One byte of the encrypted payload is modified. AES-GCM detects the modification and authenticated decryption fails.

**Test 2: Modifying the recovered document**

One byte of the recovered document is modified. The digital signature verification fails, demonstrating that the document has been altered.

## 5. Theoretical Questions and Answers

### 1. Why is hybrid encryption used instead of encrypting the whole document directly with RSA?

Hybrid encryption is used because RSA is an asymmetric encryption algorithm that is computationally expensive and can only encrypt small amounts of data.

AES is a symmetric encryption algorithm that is much faster and suitable for encrypting large documents.

Therefore, hybrid encryption combines both algorithms:
- AES-256-GCM encrypts the medical document.
- RSA-OAEP encrypts the AES key using Dr. Bob's public key.

This approach provides both efficiency and security.

### 2. What is the role of AES-GCM's authentication tag?

The authentication tag is used to verify the integrity and authenticity of the encrypted data.

If an attacker modifies the encrypted payload or other authenticated data, the authentication tag verification fails during decryption.

AES-GCM therefore provides both confidentiality and integrity protection.

### 3. Why does Dr. Alice sign the original document rather than the encrypted package in this design?

Dr. Alice signs the original document because the purpose of the digital signature is to authenticate the sender and verify the integrity of the actual medical content.

After decrypting the document, Dr. Bob can verify the signature using Alice's public key.

This confirms that the original document was signed using Alice's private key and has not been modified since it was signed.

### 4. Why does Dr. Bob need his private key, while Dr. Alice's public key is used for signature verification?

The two keys serve different purposes:

- **Dr. Bob's private key:** He uses it to decrypt the AES key that was encrypted with his public key. Only Bob should possess this private key.
- **Dr. Alice's public key:** Bob uses it to verify the digital signature created with Alice's private key.

This ensures that only Bob can recover the AES key and that he can verify the origin and integrity of the document.

### 5. What happens if the encrypted payload is modified?

If an attacker modifies the encrypted payload, AES-GCM detects the modification through its authentication tag.

During decryption, authentication fails and an `InvalidTag` error is raised.

As a result, the modified document cannot be successfully decrypted and authenticated.

### 6. What would happen if an attacker replaced Alice's public key with another public key? How can the application prevent this?

If an attacker replaces Alice's public key with their own public key, Bob may incorrectly trust a forged signature if he has no way to verify the identity associated with that key.

This is known as a public-key substitution attack.

The application can prevent this attack by securely authenticating and distributing public keys. Possible methods include:
- Using digital certificates issued by trusted Certificate Authorities (CAs).
- Verifying public-key fingerprints through a trusted communication channel.
- Using a secure public-key directory with appropriate access controls.

Bob must verify that the public key genuinely belongs to Alice before using it to verify her signature.

### 7. Why is this prototype not sufficient for deployment in a real hospital?

This prototype demonstrates important cryptographic concepts, but it is not sufficient for real hospital deployment because it lacks several essential security and operational features:

- **Secure key management:** Private keys require secure storage, backup, rotation, and revocation.
- **User authentication and access control:** The system needs strong user authentication and appropriate permissions.
- **Secure communication:** Data transmission requires secure communication protocols.
- **Audit logging:** Access and document exchange activities must be recorded and monitored.
- **Patient data protection:** A real hospital system must comply with applicable healthcare data protection regulations.
- **Reliability and error handling:** A production system requires robust validation, recovery, and monitoring.
- **Infrastructure security:** Servers, databases, networks, and backups must also be protected.

Therefore, this implementation is an educational prototype and must not be used to exchange real patient information.

## 6. Testing and Results

The application was executed successfully, and the following results were obtained:

| Test                               | Expected result   | Actual result |
| RSA key generation                 | Successful        | Successful    |
| Document loading                   | Successful        | Successful    |
| Digital signature creation         | Successful        | Successful    |
| AES-256-GCM encryption             | Successful        | Successful    |
| RSA-OAEP key encryption            | Successful        | Successful    |
| AES key recovery                   | Successful        | Successful    |
| Document decryption                | Successful        | Successful    |
| Signature verification             | VALID             | VALID         |
| Encrypted payload modification     | Detected          | Detected      |
| Recovered document modification    | Invalid signature | Detected      |

### Execution Output

The program displayed the following important messages:

```text
[1] Key pairs generated successfully.
[2] Original medical document loaded.
[3] Digital signature created by Dr. Alice.
[4] Document encrypted with AES-256-GCM.
[5] AES key encrypted with Dr. Bob's RSA public key.
[6] Secure package saved: medical_package.json

--- Recipient side: Dr. Bob ---

AES key recovered successfully.
Document decrypted successfully.
Signature verification: VALID

The document is authentic and has not been modified.

--- TAMPERING TESTS ---

Test 1: Modifying the encrypted payload...
SUCCESS: AES-GCM detected the modification.
Authenticated decryption FAILED as expected.

Test 2: Modifying the recovered document...
Signature verification: INVALID
SUCCESS: Digital signature detected the modification.
```

The results demonstrate that the application successfully performs encryption, decryption, signature verification, and tampering detection.

## 7. How to Run the Program

### Requirements

- Python 3
- `cryptography` library

Install the required library:

```bash
pip install cryptography
```

### Project Files

```text
Exercise06_Secure_Medical_Document_Exchange/
│
├── secure_exchange.py
├── medical_report.txt
└── README.md
```

The program also generates supporting files, including RSA keys, the encrypted package, and the decrypted document.

### Execution

Open a terminal in the Exercise 06 directory and run:

```bash
py secure_exchange.py
```

Follow the prompts to create passwords for Alice's and Bob's private keys.


## 8. Conclusion

This exercise demonstrates how cryptographic techniques can be combined to build a secure medical document exchange system.

AES-256-GCM provides confidentiality and integrity protection, RSA-OAEP protects the AES encryption key, and RSA-PSS digital signatures allow the recipient to verify the sender and the integrity of the original document.
