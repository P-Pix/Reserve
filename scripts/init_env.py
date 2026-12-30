"""Create local instance secrets, without overwriting an existing .env file."""

import argparse
import os
from pathlib import Path
import secrets


def create_env(path):
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    descriptor = os.open(path, flags, 0o600)

    with os.fdopen(descriptor, "w", encoding = "utf-8") as output:
        for name in ("RESERVE_DB_PASSWORD", "RESERVE_OWNER_PASSWORD", "RESERVE_APP_PASSWORD"):
            output.write(f"{name}={secrets.token_hex(32)}\n")


def main():
    parser = argparse.ArgumentParser(description = __doc__)
    parser.add_argument("--output", type = Path, default = Path(".env"))
    args = parser.parse_args()

    try:
        create_env(args.output)
    except FileExistsError:
        parser.exit(1, "Configuration already exists; no changes made.\n")

    print("Local configuration created; keep it private.")


if __name__ == "__main__":
    main()
