
from getpass import getpass

from backend.database.dependencies import SessionLocal
from backend.models.user import User
from backend.core.security import hash_password, verify_password

EMAIL = EMAIL = "admin@churnguard.com"

new_password = getpass("Enter your new Admin password: ")
confirm_password = getpass("Confirm your new Admin password: ")

if new_password != confirm_password:
    raise SystemExit("Passwords do not match.")

if len(new_password) < 12:
    raise SystemExit("Password must be at least 12 characters.")

db = SessionLocal()

try:
    admin = db.query(User).filter(User.email == EMAIL).first()

    if not admin:
        raise SystemExit("Admin account not found.")

    admin.hashed_password = hash_password(new_password)
    db.commit()
    db.refresh(admin)

    print("Admin password reset successfully!")
    print("Password verification:", verify_password(
        new_password, admin.hashed_password
    ))

finally:
    db.close()
