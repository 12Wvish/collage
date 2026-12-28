"""
create_admin.py
---------------
PRIVATE admin initialization script.

This is the ONLY way to create an admin account.
There is NO public admin registration in the main application.

Run once after setting up the database:
    python create_admin.py
"""

from authentication.auth import hash_password
from database import execute
from utils.validation import email, password, required


def main():
    print("=" * 50)
    print("  Secure Admin Account Initialization")
    print("  (This script is not accessible from the main menu)")
    print("=" * 50)

    name          = required("  Admin full name   : ")
    admin_email   = email   ("  Admin email       : ")
    raw_password  = password("  Password          : ")
    confirm       = required("  Confirm password  : ")

    if raw_password != confirm:
        print("  Passwords do not match. Aborting.")
        return

    try:
        execute(
            "INSERT INTO admins (full_name, email, password_hash) VALUES (%s, %s, %s)",
            (name, admin_email, hash_password(raw_password)),
        )
        print(f"\n  Admin account for '{name}' created successfully.")
        print("  You can now log in from the main menu using option 5.")
    except Exception as exc:
        print(f"  Could not create admin: {exc}")


if __name__ == "__main__":
    main()
