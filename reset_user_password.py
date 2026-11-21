
from getpass import getpass

from backend.database.dependencies import SessionLocal
from backend.models.user import User
from backend.core.security import hash_password, verify_password

EMAIL = "aniket.test@example.com"


def reset_user_password():
    new_password = getpass("Enter new password: ")
    confirm_password = getpass("Confirm new password: ")

    if new_password != confirm_password:
        raise SystemExit("Error: Passwords do not match.")

    if len(new_password) < 12:
        raise SystemExit("Error: Password must be at least 12 characters.")

    db = SessionLocal()

    try:
        user = db.query(User).filter(User.email == EMAIL).first()

        if not user:
            raise SystemExit("Error: User not found.")

        new_hash = hash_password(new_password)

        user.hashed_password = new_hash
        db.commit()
        db.refresh(user)

        print("\nPassword updated successfully!")
        print("Hash format:", user.hashed_password.startswith("$argon2id$"))
        print("Hash length:", len(user.hashed_password))
        print(
            "Password verification:",
            verify_password(new_password, user.hashed_password)
        )

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    reset_user_password()
