from passlib.context import CryptContext

# Configure Argon2id as the hashing algorithm
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain text password against its hash.
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Generate a secure Argon2id hash for the given password.
    """
    return pwd_context.hash(password)
