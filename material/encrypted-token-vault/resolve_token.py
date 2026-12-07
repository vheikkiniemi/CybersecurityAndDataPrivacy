#! /usr/bin/python3
"""Find the ciphertext for a token and decrypt it with the vault key."""

import sqlite3
from cryptography.fernet import InvalidToken

from vault_common import VAULT, load_cipher

cipher = load_cipher()
token = input("Enter a token: ").strip()

if not VAULT.is_file():
    raise SystemExit("Vault missing. Run tokenize_value.py first.")

try:
    with sqlite3.connect(VAULT.as_uri() + "?mode=ro", uri=True) as db:
        row = db.execute(
            "SELECT encrypted_value FROM tokens WHERE token = ?",
            (token,),
        ).fetchone()
except sqlite3.Error as error:
    raise SystemExit(f"Could not read the vault: {error}") from None

if row is None:
    raise SystemExit("Token not found.")

try:
    value = cipher.decrypt(row[0].encode("ascii")).decode("utf-8")
except (InvalidToken, UnicodeError):
    raise SystemExit("Decryption failed. Check the key and ciphertext.") from None

print(f"Original value: {value}")
