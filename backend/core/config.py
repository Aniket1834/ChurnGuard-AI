
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# JWT configuration
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)

# Validate JWT secret
if not JWT_SECRET_KEY:
    raise ValueError("JWT_SECRET_KEY is missing from .env")

# Validate secret strength for HS256
if JWT_ALGORITHM == "HS256" and len(JWT_SECRET_KEY.encode("utf-8")) < 32:
    raise ValueError(
        "JWT_SECRET_KEY must be at least 32 bytes for HS256"
    )

# Validate token expiration
if JWT_ACCESS_TOKEN_EXPIRE_MINUTES <= 0:
    raise ValueError(
        "JWT_ACCESS_TOKEN_EXPIRE_MINUTES must be greater than zero"
    )
