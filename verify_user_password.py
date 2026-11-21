
from getpass import getpass

from backend.database.dependencies import SessionLocal
from backend.models.user import User
from backend.core.security import verify_password

EMAIL = "aniket.test@example.com"

db = SessionLocal()

try:
    user = db.query(User).filter(
        User.email == EMAIL
    ).first()

    if not user:
        print("User found: False")

    else:
        print("User found: True")
        print("Account active:", user.is_active)
        print("User role:", user.role.value)

        print(
            "Argon2 hash format:",
            user.hashed_password.startswith("$argon2")
        )

        test_password = getpass("Enter password to verify: ")

        print(
            "Password verified:",
            verify_password(
                test_password,
                user.hashed_password
            )
        )

finally:
    db.close()
