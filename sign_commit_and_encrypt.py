#!/usr/bin/env python3
"""
Step 6: Sign the git commit hash with student private key (RSA-PSS SHA-256, max salt length),
then encrypt the signature with instructor_public.pem (RSA-OAEP SHA-256).
Saves the base64-encoded encrypted signature to `encrypted_signature.txt`.
(Do NOT commit encrypted_signature.txt unless instructor tells you to.)
"""

import base64
import subprocess
import sys
from pathlib import Path

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa


def load_private_key(path: str = "student_private.pem"):
    data = Path(path).read_bytes()
    return serialization.load_pem_private_key(data, password=None)


def load_instructor_public_key(path: str = "instructor_public.pem"):
    data = Path(path).read_bytes()
    return serialization.load_pem_public_key(data)


def get_current_commit_hash(repo_dir: str = ".") -> str:
    """Return the full commit hash (hex) of HEAD."""
    try:
        out = subprocess.check_output(
            ["git", "-C", repo_dir, "rev-parse", "HEAD"], stderr=subprocess.STDOUT
        )
        return out.decode("utf-8").strip()
    except subprocess.CalledProcessError as e:
        print("Error obtaining git commit hash:", e.output.decode("utf-8"), file=sys.stderr)
        raise


def sign_commit_hash(commit_hash_hex: str, private_key: rsa.RSAPrivateKey) -> bytes:
    """
    Sign the commit hash (hex string) using RSA-PSS with SHA-256 and maximum salt length.
    Return raw signature bytes.
    """
    # We sign the raw bytes of the hex string (UTF-8)
    message = commit_hash_hex.encode("utf-8")

    signature = private_key.sign(
        message,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    return signature


def encrypt_signature_with_instructor(signature: bytes, instructor_pubkey) -> bytes:
    """
    Encrypt signature bytes using instructor public key via RSA-OAEP (SHA-256, MGF1-SHA256).
    Returns raw ciphertext bytes.
    """
    ciphertext = instructor_pubkey.encrypt(
        signature,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    return ciphertext


def main():
    # 1) Load keys
    priv = load_private_key("student_private.pem")
    instr_pub = load_instructor_public_key("instructor_public.pem")

    # 2) Get commit hash
    commit_hash = get_current_commit_hash(".")  # must be exact repo working dir
    print("Commit hash:", commit_hash)

    # 3) Sign commit hash
    signature = sign_commit_hash(commit_hash, priv)

    # 4) Encrypt signature with instructor public key
    ciphertext
