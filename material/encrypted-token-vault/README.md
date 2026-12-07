# Tokenization Lab 2 · Encrypt the Vault Values

In Lab 1, a copy of the SQLite database revealed every original value. In
this lab, the first script encrypts each original value with Fernet
authenticated symmetric encryption before writing it to SQLite. The second
script uses the token to look up the ciphertext and the same key to decrypt
it. The lookup token remains visible so SQLite can search for it.

## 1. Set up on Debian or Ubuntu

Extract the ZIP and open a terminal in the extracted directory.

```bash
sudo apt install python3-cryptography sqlite3
```

Generate a key once as your normal user. These commands create the key
outside the demo directory and prevent accidentally overwriting an existing key.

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

If the key already exists, keep using it. You need the original key to decrypt
values written with it.

## 2. Store and inspect a value

Run `python3 tokenize_value.py` and enter `alex@example.com` at the
prompt. The terminal hides what you type. Copy the full lookup token.

```bash
sqlite3 -readonly -header -column protected_vault.db \
  'SELECT token, encrypted_value FROM tokens;'
```

Compare this output with the `tokens` table from Lab 1. Which column can you
still read directly, and which one now contains ciphertext?

## 3. Resolve the token

Run `python3 resolve_token.py` and paste the lookup token. The original
email address should appear.

## 4. Simulate a copy of the database without its key

Copy the database, both scripts, and their shared module into a temporary
directory. Run the resolver with that directory as its temporary HOME so
it cannot find the demo key. Check that the copied database is still
readable in SQLite.

```bash
copy_dir=$(mktemp -d)
cp protected_vault.db tokenize_value.py resolve_token.py vault_common.py "$copy_dir/"
sqlite3 -readonly -header -column "$copy_dir/protected_vault.db" \
  'SELECT token, encrypted_value FROM tokens;'
HOME="$copy_dir" python3 "$copy_dir/resolve_token.py"
```

**Discuss:** What could someone learn from the database copy alone? What
changes if they obtain the key as well?

Use fictional data. This demo encrypts the original values and leaves the
database structure and lookup tokens visible. Both scripts run under the
same Linux user and can use the key. Lab 2 creates a fresh
`protected_vault.db`. Any earlier plaintext database still contains its
original values.
