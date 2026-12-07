#! /usr/bin/python3
"""Shared paths and key loading for the classroom demo."""

from pathlib import Path
from cryptography.fernet import Fernet

VAULT = Path(__file__).resolve().with_name("protected_vault.db")
KEY = Path.home() / ".config" / "token-vault-demo" / "vault.key"


def load_cipher():
    try:
        return Fernet(KEY.read_bytes().strip())
    except FileNotFoundError:
        raise SystemExit(f"Key file missing: {KEY}") from None
    except (OSError, ValueError):
        raise SystemExit(f"Cannot read a valid Fernet key from {KEY}.") from None
