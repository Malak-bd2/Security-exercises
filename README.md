# Security and Cryptography Exercises

## About This Repository

This repository contains practical exercises completed as part of the **Security and Cryptography** coursework.

The objective is to understand fundamental cybersecurity concepts and apply cryptographic techniques using Python.

The exercises focus on password security, file integrity, secure document exchange, encryption, digital signatures, and tampering detection.

All implementations are developed for educational purposes using Python.

## Technologies Used

- **Python 3**
- **Hashlib:** Cryptographic hashing.
- **Secrets:** Secure random number generation.
- **HMAC:** Secure hash comparison.
- **JSON:** Data storage.
- **Cryptography library:** Encryption, decryption, and digital signatures.
- **SHA-256:** Cryptographic hash function.
- **PBKDF2-HMAC:** Password-based key derivation.
- **AES-256-GCM:** Authenticated symmetric encryption.
- **RSA:** Asymmetric cryptography.
- **RSA-OAEP:** Secure encryption of AES keys.
- **RSA-PSS:** Digital signatures.

## Repository Structure

```text
Security-Exercises/
│
├── Exercise05_Secure_Password_File_Integrity/
│   ├── README.md
│   ├── secure_manager.py
│   └── test_file.txt
│
├── Exercise06_Secure_Medical_Document_Exchange/
│   ├── README.md
│   ├── secure_exchange.py
│   └── medical_report.txt
│
└── README.md
```  

## Exercises

### Exercise 05: Secure Password and File Integrity Manager

This exercise focuses on password protection and file integrity verification.

**Main features:**
- Password registration using a random salt.
- Password hashing with PBKDF2-HMAC-SHA256.
- Secure password verification using `hmac.compare_digest`.
- SHA-256 file hashing.
- File integrity verification.
- Avalanche effect demonstration.

[Go to Exercise 05: Secure Password and File Integrity Manager](./Exercise05_Secure_Password_File_Integrity/)

### Exercise 06: Secure Medical Document Exchange

This exercise simulates the secure exchange of a medical document between two users, Dr. Alice and Dr. Bob.

**Main features:**
- RSA key pair generation.
- Digital signatures using RSA-PSS.
- Document encryption using AES-256-GCM.
- AES key encryption using RSA-OAEP.
- Secure document decryption.
- Digital signature verification.
- Tampering detection and integrity testing.

[Go to Exercise 06: Secure Medical Document Exchange](./Exercise06_Secure_Medical_Document_Exchange/)
##
