#!/usr/bin/env python3
"""
Cron script to log 2FA codes every minute.
"""

import os
import sys
from datetime import datetime, timezone

import pyotp  # if your project already uses pyotp

SEED_FILE = "/data/seed.txt"


def read_seed():
    """
    1. Read hex seed from persistent storage.
    - File path: /data/seed.txt
    - Strip whitespace and newlines.
    """
    if not os.path.exists(SEED_FILE):
        print(f"ERROR: Seed file not found at {SEED_FILE}", file=sys.stderr)
        sys.exit(1)

    with open(SEED_FILE, "r", encoding="utf-8") as f:
        hex_seed = f.read().strip()

    if not hex_seed:
        print("ERROR: Seed file is empty", file=sys.stderr)
        sys.exit(1)

    return hex_seed


def generate_totp_code(hex_seed: str) -> str:
    """
    2. Generate current TOTP code from hex seed.
    - Convert hex -> bytes -> base32
    - Use same TOTP parameters as your main app.
    """
    # Convert hex string to bytes
    try:
        key_bytes = bytes.fromhex(hex_seed)
    except ValueError:
        print("ERROR: Seed is not valid hex", file=sys.stderr)
        sys.exit(1)

    # Convert to base32 as required by pyotp
    import base64

    base32_secret = base64.b32encode(key_bytes).decode("utf-8")

    # Create TOTP object (30-second step, 6 digits by default)
    totp = pyotp.TOTP(base32_secret)

    # Generate current code
    code = totp.now()
    return code


def get_utc_timestamp() -> str:
    """
    3. Get current UTC timestamp in format: YYYY-MM-DD HH:MM:SS
    """
    now_utc = datetime.now(timezone.utc)
    return now_utc.strftime("%Y-%m-%d %H:%M:%S")


def main():
    # Step 1: read seed
    hex_seed = read_seed()

    # Step 2: generate TOTP
    code = generate_totp_code(hex_seed)

    # Step 3: timestamp
    ts = get_utc_timestamp()

    # Step 4: print formatted line
    # Cron will append this to /cron/last_code.txt
    print(f"{ts} - 2FA Code: {code}")


if __name__ == "__main__":

    main()