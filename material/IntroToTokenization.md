> [!NOTE]
> **🇬🇧 Note on the use of AI:** AI tools such as ChatGPT, Gemini, and Copilot were used to help develop this material.  
> **🇫🇮 Huomio tekoälyn käytöstä:** Tämän materiaalin laatimisessa on hyödynnetty tekoälytyökaluja, kuten ChatGPT:tä, Geminiä ja Copilotia.  

# 🛡️ Tokenization and Data Protection

## 🔎 1. What Is Tokenization?

**Tokenization replaces a sensitive value with a substitute called a token.** An application can use the token as a reference. In a vault-based design, a protected store holds the mapping between the token and the original value. A service with access to the mapping can resolve the token.

| Example | Original value | What the application uses |
|---|---|---|
| Saved payment card | Card number | A payment token that the shop sends to the payment provider for a later purchase |
| Equipment pickup | Borrower’s email address | A random token printed on the pickup ticket |
| Customer analytics | Customer identifier | A token that links records without putting the original identifier in the analytics dataset |

## 🔄 2. How Does the Data Flow?

In the equipment pickup example, the writer receives a fictional email address, generates a random lookup token, and stores the mapping in SQLite. The student can copy the token onto a pickup ticket. At pickup, the reader takes that token, queries SQLite, and returns the original address.

The token in these labs is generated independently of the email address. Entering the same address twice creates two separate mappings. The two tokens can still resolve to the same address.

> 💡 The token is the lookup reference. The vault is what makes that reference meaningful.

## 🔐 3. Tokenization, Hashing, and Encryption

| Method | What it produces | How the original value is recovered or checked | Example |
|---|---|---|---|
| **Tokenization** | A substitute reference | A vault-based system looks up the mapping. | Resolve an equipment pickup token to an email address. |
| **Hashing** | A digest | There is no inverse operation. Recalculate the digest of a candidate and compare. | Verify a password using Argon2id and the stored salt and parameters. |
| **Symmetric encryption** | Ciphertext | Use the same secret key to encrypt and decrypt. | Encrypt the original values in the token vault with Fernet. |
| **Asymmetric encryption** | Ciphertext | Encrypt with the recipient’s public key and decrypt with the matching private key. | Use RSA-OAEP to encrypt a short secret for a recipient. |

Tokenization and encryption can work together. In Lab 2, the application uses a random token for lookup and symmetric encryption to protect the associated original value.

## 🐧 4. Log In to the Vault Server

Connect to the Vault server on port 223 using the personal username you created in S2. Use the password you set during S2 onboarding and the six-digit code from your authenticator app.

Both demos and their dependencies are ready to use. The demo directories are in your home directory on Vault. Use `ls ~` to find them, then open the directory for the lab you are working on.

Use fictional data such as `alex@example.com`. Tokens and ciphertext vary between runs. Copy your own token when resolving a value.

## 🧪 5. Lab 1 · A Vault with Plaintext Values

Open the plaintext tokenization demo directory in your home directory. Run the writer and enter the fictional address at the prompt.

```bash
python3 tokenize_value.py
```

Example interaction:

```text
Enter a fictional value: alex@example.com
Token: tok_50f8d10f20a145a0cacccd4e20d75974
```

The first run creates `vault.db`. Inspect the mapping directly in SQLite.

```bash
sqlite3 -readonly -header -column vault.db \
  'SELECT token, original_value FROM tokens;'
```

```text
token                                 original_value
------------------------------------  ----------------
tok_50f8d10f20a145a0cacccd4e20d75974  alex@example.com
```

Run the reader and paste the token from your own run.

```bash
python3 resolve_token.py
```

```text
Enter a token: tok_50f8d10f20a145a0cacccd4e20d75974
Original value: alex@example.com
```

**Observation.** A copy of this database gives the reader both columns. The original email address is visible directly in SQLite.

## 🧪 6. Lab 2 · Encrypt the Original Values

Open the encrypted token vault demo directory in your home directory. Generate a key once as your normal user. These commands create the key outside the demo directory and prevent accidentally overwriting an existing key.

```bash
(
  umask 077
  mkdir -p "$HOME/.config/token-vault-demo"
  set -o noclobber
  python3 -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())' \
    > "$HOME/.config/token-vault-demo/vault.key"
  cat $HOME/.config/token-vault-demo/vault.key
)
```

Run the writer and enter `alex@example.com`. The terminal hides the value as you type.

```bash
python3 tokenize_value.py
```

```text
Enter a fictional value (hidden):
Token: tok_d932cfac4468de6ed8fc05c4b42372f5
```

The writer encrypts the value before putting it into the new database, `protected_vault.db`. Inspect the first 24 characters of the ciphertext to keep the output readable.

```bash
sqlite3 -readonly -header -column protected_vault.db \
  'SELECT token, substr(encrypted_value, 1, 24) AS ciphertext_prefix FROM tokens;'
```

```text
token                                 ciphertext_prefix
------------------------------------  ------------------------
tok_d932cfac4468de6ed8fc05c4b42372f5  gAAAAABpXjZxncfe9ZwEJ5fR
```

Run the reader and paste your Lab 2 lookup token. It retrieves the ciphertext and decrypts it with the original key.

```bash
python3 resolve_token.py
```

```text
Enter a token: tok_d932cfac4468de6ed8fc05c4b42372f5
Original value: alex@example.com
```

## 🔍 7. What Does a Database Copy Reveal?

Copy the Lab 2 database and resolver to a temporary directory. Give the resolver a temporary home directory so it looks for the key there. This simulates a database copy without the encryption key.

```bash
copy_dir=$(mktemp -d)
cp protected_vault.db resolve_token.py vault_common.py "$copy_dir/"
sqlite3 -readonly "$copy_dir/protected_vault.db" \
  'SELECT token, substr(encrypted_value, 1, 24) FROM tokens;'
HOME="$copy_dir" python3 "$copy_dir/resolve_token.py"
```

SQLite still shows the lookup token and ciphertext prefix. The resolver stops with `Key file missing:` followed by a path inside the temporary directory.

| What someone obtains | Lab 1 | Lab 2 |
|---|---|---|
| Database copy only | Lookup tokens and original values | Lookup tokens and ciphertext |
| Database copy and the Lab 2 key | Original values are already readable | The key can decrypt the stored values |

## 🕵️ 8. What Does the Demo Protect?

- **Database disclosure.** Encrypting the original values protects them if someone obtains only the Lab 2 database copy. The schema, lookup tokens, and row count are still visible.
- **Access to the key.** Both demo scripts run under the same Linux account. Someone with access to both the database and that account’s key can decrypt the values.
- **Loss of the key.** If the key is lost, the stored ciphertext cannot be recovered through the resolver. A real system needs a recovery plan for keys as well as databases.
- **Earlier plaintext copies.** Lab 2 creates a new database. The Lab 1 database and any copies of it still contain plaintext.