#!/usr/bin/env python3
"""Look up a token in the vault and print its original value."""

from pathlib import Path
import sqlite3

vault = Path(__file__).resolve().with_name("vault.db")
token = input("Enter a token: ").strip()

if not vault.is_file():
    raise SystemExit("Vault missing. Run tokenize_value.py first.")

try:
    # Read-only mode prevents this script from creating or changing the vault.
    with sqlite3.connect(vault.as_uri() + "?mode=ro", uri=True) as db:
        row = db.execute(
            "SELECT original_value FROM tokens WHERE token = ?",
            (token,),
        ).fetchone()
except sqlite3.Error as error:
    raise SystemExit(f"Could not read the vault: {error}") from None

if row is None:
    raise SystemExit("Token not found.")

print(f"Original value: {row[0]}")
