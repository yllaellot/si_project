# File Vault

A file encryption project for the Information Security course (topic 28).
Requires Python 3.12 or later and uv. Run commands from the repository root.

## Getting started

Run `uv run --extra gui vault-gui` to open the desktop app. Choose an action,
select a file or folder, and pick a new output path. Keep your password safe.
There is no password recovery option.

The same operations are available in the terminal. These examples use a file
named `notes.txt` and a folder named `photos`.

```sh
uv run vault encrypt notes.txt notes.vlt
uv run vault passwd notes.vlt
uv run vault decrypt notes.vlt restored.txt
uv run vault encrypt photos photos.zip.vlt
uv run vault decrypt photos.zip.vlt photos.zip
```

Enter passwords when prompted. Encryption and decryption keep the original
and refuse to overwrite existing files. Folders decrypt to ZIP archives.
Extract them separately. Folders containing symbolic links are unsupported.

## How it works

Each file gets a random AES-256-GCM key. The header stores an encrypted copy
of that key. File Vault derives the wrapping key from the password and a
random salt using Argon2id. A wrong password or damaged ciphertext fails
authentication before the app writes any output.

Changing the password verifies the entire file and replaces it in place.
It protects the same file key with a new password. Older copies still open
with the old password. If the file key was exposed, decrypt the file and
encrypt it again to generate a fresh key.

File sizes remain visible. The entire file or ZIP archive must fit in memory.
The destination file system must support hard links. This educational
prototype has not undergone an independent security audit.

## Report and checks

[report.ipynb](report.ipynb) includes benchmark results and plots. Rerunning
the notebook refreshes the results for your machine. Peak memory readings
are available only on Linux.

```sh
uv run --locked --group report jupyter execute --inplace report.ipynb
uv run --locked --extra gui pytest -q
uv run --locked ruff check
uv run --locked ruff format --check
uv run --locked --extra gui ty check
```
