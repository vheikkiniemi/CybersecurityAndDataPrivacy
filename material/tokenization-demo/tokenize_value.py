#!/usr/bin/env python3
"""Create a vault if needed and store a new token-to-value mapping."""

import os
from pathlib import Path
import secrets
import sqlite3

vault = Path(__file__).resolve().with_name("vault.db")
value = input("Enter a fictional value: ")
if not value.strip():
    raise SystemExit("Enter a non-empty value.")

token = "tok_" + secrets.token_hex(16)

# Restrict newly created files to the current Linux user.
os.umask(0o077)
try:
    with sqlite3.connect(vault) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS tokens (
                token TEXT PRIMARY KEY NOT NULL,
                original_value TEXT NOT NULL
            )
        """)
        db.execute(
            "INSERT INTO tokens (token, original_value) VALUES (?, ?)",
            (token, value),
        )
except sqlite3.Error as error:
    raise SystemExit(f"Could not save the token: {error}") from None

print(f"Token: {token}")
