# Tokenization Lab 1 · The Observatory Vault

A fictional observatory prints pickup tickets for equipment loans. The ticket
shows a random token. At the pickup desk, a separate script uses the token to
retrieve the borrower's email address from a local vault.

## Requirements

Use a Linux terminal with Python 3 and its standard SQLite module. Extract the
ZIP and run the commands from the extracted directory. Both scripts use the
same `vault.db` file next to the scripts.

## Create and resolve a token

1. Run `python3 tokenize_value.py` and enter `alex@example.com` at the prompt.
   The script creates the vault on its first run, generates a random token,
   and stores the token and the email address together.
2. Copy the full token after `Token:`. Run `python3 resolve_token.py` and paste
   it at the prompt. Confirm that the script prints `alex@example.com`.
3. Tokenize the same address again. Resolve both tokens and record what you
   observe.
4. Try looking up `tok_unknown` and record the result.

## Explain what happened

- What goes on the pickup ticket, and what stays in the vault?
- Why can two different tokens resolve to the same email address?
- What would someone learn if they could read the vault database?

Use fictional data only. This classroom vault stores original values in
plaintext. Both scripts run as the same Linux user, so the two scripts
illustrate different roles without enforcing separate access permissions.

## Inspect the Token Vault with SQLite

Open a Linux terminal in the directory containing the scripts. If you have just extracted the ZIP, first run `python3 tokenize_value.py` and enter a fictional value. This creates `vault.db`.

### 1. Open the database

```bash
sqlite3 -readonly vault.db
```

If the `sqlite3` command is missing on Debian or Ubuntu, install it with `sudo apt install sqlite3`.

### 2. Display the table contents

At the `sqlite>` prompt, enter these commands:

```sql
.tables
.headers on
.mode column
SELECT token, original_value FROM tokens;
```

Each row shows the **random token** and the **original value** stored alongside it. If you tokenize the same email address twice, the table will show two different tokens with the same original value.

To inspect the table definition, run `.schema tokens`. To close SQLite, run `.quit`.

### One-line version

To print the table directly from the Linux shell without opening the interactive prompt:

```bash
sqlite3 -readonly -header -column vault.db 'SELECT token, original_value FROM tokens;'
```