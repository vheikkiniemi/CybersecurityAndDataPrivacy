#! /usr/bin/python3
"""Generate a token and store the original value as ciphertext."""

from getpass import getpass
import os
import secrets
import sqlite3

from vault_common import VAULT, load_cipher

cipher = load_cipher()
value = getpass("Enter a fictional value (hidden): ")
if not value.strip():
    raise SystemExit("Enter a non-empty value.")

token = "tok_" + secrets.token_hex(16)
encrypted_value = cipher.encrypt(value.encode("utf-8")).decode("ascii")

os.umask(0o077)
try:
    with sqlite3.connect(VAULT) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS tokens (
                token TEXT PRIMARY KEY NOT NULL,
                encrypted_value TEXT NOT NULL
            )
        """)
        db.execute(
            "INSERT INTO tokens (token, encrypted_value) VALUES (?, ?)",
            (token, encrypted_value),
        )
except sqlite3.Error as error:
    raise SystemExit(f"Could not save the token: {error}") from None

print(f"Token: {token}")
