# Login route: POST /login returns a JWT access token.
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from .. import models, utils, oauth2, schemas
from ..database import get_db

# No prefix, so the path stays /login
router = APIRouter(tags=["Authentication"])


# Expects form data (not JSON): "username" holds the email, plus "password".
# In Postman use Body > x-www-form-urlencoded.
@router.post("/login", response_model=schemas.Token)
def login(user_credentials: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == user_credentials.username).first()

    # Same message for a wrong email and a wrong password, so nobody can tell which emails exist
    if user is None or not utils.verify_password(user_credentials.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")


    # The client sends this back as "Authorization: Bearer <token>" on protected routes
    access_token = oauth2.create_access_token(data={"user_id": user.id})
    return {"access_token": access_token, "token_type": "bearer"}
