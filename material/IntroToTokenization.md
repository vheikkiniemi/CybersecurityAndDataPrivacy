> [!NOTE]
> **🇬🇧 Note on the use of AI:** AI tools such as ChatGPT, Gemini, and Copilot were used to help develop this material.  
> **🇫🇮 Huomio tekoälyn käytöstä:** Tämän materiaalin laatimisessa on hyödynnetty tekoälytyökaluja, kuten ChatGPT:tä, Geminiä ja Copilotia.  


# Tokenization, Hashing, and Encryption

Tokenization, hashing, and encryption all change how data is represented. Each serves a different purpose. A payment system can use a **token** to refer to a saved card, a website can use a **password hash** to verify a login, and a messaging app can use **encryption** to keep a message confidential.

## 1. Tokenization

In data security, **tokenization** replaces a sensitive value with a substitute called a **token**. The application can store and use the token as a reference. In a common design, a protected **token vault** holds the mapping between the token and the original value. An authorized system can look up the original value when needed.

| Example | Original value | Token | How the token is used |
|---|---|---|---|
| Saved payment card | A customer’s card number | `tok_card_7F3A` | An online shop stores the token and sends it to the payment provider when the customer uses the saved card. |
| Customer analytics | `alex@example.com` | `cust_84K2` | Analysts can link events to the same customer without including the email address in their dataset. |

A token can still be sensitive. For example, a customer token that links multiple records can reveal patterns about the same person even if the dataset omits their name and email address.

## 2. Comparing tokenization, hashing, and encryption

**Both types of encryption use keys.** Symmetric encryption uses a shared secret key. Asymmetric encryption uses a pair of related keys, one public and one private.

| Method | Main purpose | What it produces | Can the original data be recovered? | Example |
|---|---|---|---|---|
| **Tokenization** | Replace a sensitive value with a reference an application can use | A token, such as `tok_card_7F3A` | In a vault-based design, an authorized service can look up the original value using the token. | An online shop stores a payment token and sends it to the payment provider when the customer uses their saved card. |
| **Hashing** | Compare or verify data using a digest | A fixed-length hash digest | There is no inverse operation. A candidate input can be hashed and checked against the digest. | Compare the SHA-256 digest of a downloaded file with an expected digest from a trusted source. |
| **Symmetric encryption** | Keep data confidential using a shared secret key | Ciphertext | Yes. The same secret key is used to encrypt and decrypt. | Encrypt a backup with AES-256-GCM and use the same key to restore it. |
| **Asymmetric encryption** | Encrypt data for a recipient using their public key | Ciphertext | Yes. The recipient decrypts it with the matching private key. | Use RSA-OAEP with the recipient’s verified public key to encrypt a symmetric key for a file. |

### Hashing example · Verifying a password

When a user creates a password, the application generates a random **salt** and stores the salt and the output of a password-hashing algorithm such as **Argon2id**. At the next login, the application processes the submitted password with the stored salt and compares the result with the stored hash. Password-hashing algorithms make each guess more costly to test than a fast general-purpose hash such as SHA-256.

### Symmetric encryption example · Protecting a backup

A backup tool encrypts a file with **AES-256-GCM** using a secret key. During restoration, the tool uses the same key to decrypt the file and verify that the encrypted data has not been altered. Anyone who obtains the key and the encrypted backup can decrypt it.

### Asymmetric encryption example · Sending an encrypted file

Alice wants to send Bob a confidential file. She encrypts the file with a fresh symmetric key, then encrypts that key with **Bob’s verified public key** using RSA-OAEP. Bob uses his **private key** to recover the symmetric key and then uses the symmetric key to decrypt the file. This is **hybrid encryption**. The asymmetric operation protects the small key, and the symmetric operation handles the file.