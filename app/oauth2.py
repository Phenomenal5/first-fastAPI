# JWT helpers: create a token at login, and check it on protected routes.
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone

import jwt

from .config import settings
from . import models
from .database import get_db



# Reads the token from the "Authorization: Bearer <token>" header.
# If the header is missing it returns 401 on its own.
# tokenUrl tells the Authorize button in /docs where to log in.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


# Sign the data (e.g. {"user_id": 3}) into a token that expires after the configured minutes
def create_access_token(data: dict) -> str:
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode.update({"exp": expire})

    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)



# Dependency for protected routes: returns the logged-in user or stops the request with 401.
# Usage in a route: current_user: models.User = Depends(oauth2.get_current_user)
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # Checks the signature and the expiry; a fake, broken or expired token raises InvalidTokenError
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except jwt.InvalidTokenError:
        raise credentials_exception

    user_id = payload.get("user_id")
    if user_id is None:
        raise credentials_exception

    # Load the user, so a token for a deleted user stops working
    user = db.get(models.User, user_id)
    if user is None:
        raise credentials_exception
    return user
