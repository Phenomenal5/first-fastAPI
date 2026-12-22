# Reuseable helper functions for the app
from pwdlib import PasswordHash

# Uses Argon2, the currently recommended password hashing algorithm
password_hash = PasswordHash.recommended()


# Turn a plain password into a one-way hash before saving it
def hash_password(password: str) -> str:
    return password_hash.hash(password)

# Check a login attempt against the stored hash. Plain password goes first.
def verify_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)
