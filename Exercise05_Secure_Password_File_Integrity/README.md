# Exercise 05: Secure Password and File Integrity Manager

## 1. Objective

The objective of this exercise is to develop a Python application that demonstrates password protection and file integrity verification using cryptographic hash functions.

## 2. Technologies Used

- Python
- hashlib
- secrets
- hmac
- json
- os
- getpass

## 3. Application Features

1. Register a password using PBKDF2-HMAC-SHA256 and a random salt.
2. Verify a password using secure hash comparison.
3. Calculate a file's SHA-256 hash.
4. Verify file integrity by comparing hashes.
5. Demonstrate the avalanche effect using SHA-256.

## 4. Answering the questions

### Q1. Why is a cryptographic hash function called a one-way function?

A cryptographic hash function is called a one-way function because it is easy to calculate the hash of a given input, but computationally infeasible to recover the original input from its hash.

### Q2. Why is it not appropriate to store passwords in plaintext?

Storing passwords in plaintext is dangerous because anyone who gains access to the password database can read the original passwords directly. Passwords should instead be stored using a secure password-hashing method.

### Q3. What is the purpose of a salt? Why should each password have a different salt?

A salt is a random value added to a password before deriving its hash. Each password should have a unique salt to ensure that identical passwords produce different hashes and to make rainbow table attacks less effective.

### Q4. Why do we use PBKDF2 instead of a single SHA-256 calculation for passwords?

PBKDF2 performs repeated cryptographic operations using a salt and an iteration count. This makes password guessing slower and more expensive. A single SHA-256 calculation is too fast for secure password storage.

### Q5. What does the avalanche effect demonstrate?

The avalanche effect demonstrates that a small change in the input produces a significant and unpredictable change in the hash output. Ideally, changing one input bit changes approximately half of the output bits.

### Q6. How can the program detect that a file has been modified?

The program calculates the SHA-256 hash of the original file and stores it in a JSON manifest. Later, it calculates the hash again and compares it with the stored reference. If the hashes differ, the file has been modified.

### Q7. Would file integrity verification still be reliable if an attacker could modify both the file and the JSON manifest? Explain.

No. An attacker could modify the file, calculate a new hash, and replace the original hash in the manifest. The program would then incorrectly report that the file is unchanged. To prevent this, the manifest should be protected using an HMAC with a securely stored secret key or a digital signature.

## 5. How to Run

```bash
python secure_manager.py
```

## 6. Conclusion

This exercise demonstrates how cryptographic hash functions can protect passwords and verify file integrity. It also highlights the importance of salt, PBKDF2, secure comparison, and the avalanche effect.
