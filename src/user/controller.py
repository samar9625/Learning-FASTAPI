from fastapi import HTTPException, status, Request
from src.user.dtos import UserSchema, LoginSchema
from sqlalchemy.orm import Session 
from src.user.models import UserModel
from pwdlib import PasswordHash
import jwt
from src.utils.settings import settings
from datetime import datetime, timedelta

# Creating an object of PasswordHash
password_hash = PasswordHash.recommended()

# Hashing incoming Password
def get_password_hash(password):
    return password_hash.hash(password)


# Password Verification
def verify_password(password, hashed_password):
    return password_hash.verify(password, hashed_password)

# Register new user
def register(body:UserSchema, db:Session): 
    
    # Usernmae Validation
    is_user = db.query(UserModel).filter(UserModel.username == body.username).first()
    if is_user:
        raise HTTPException(400, detail="Username already exists...")

    # Email Validation
    is_user = db.query(UserModel).filter(UserModel.email == body.email).first()
    if is_user:
        raise HTTPException(400, detail="Email Adress already exists...")

    # Password Hashing
    hash_password = get_password_hash(body.password)

    # Creating a object of UserModel
    new_user = UserModel(
        name = body.name,
        username = body.username,
        hash_password = hash_password,
        email = body.email
    )

    # Commiting and adding new user on our DB
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


# Login with username and password (Registered users)
def login_user(body:LoginSchema, db:Session):
    user = db.query(UserModel).filter(UserModel.username == body.username).first()

    # Checking if Username is valid or not
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You've entered the wronng username...")

    # If usermame is correct then verify the password
    if not verify_password(body.password, user.hash_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Ypu've entered the wrong password...")

    exp_time = datetime.now() + timedelta(minutes=settings.EXP_TIME)
    token = jwt.encode({"_id":user.id, "exp":exp_time}, settings.SECRET_KEY, settings.ALGORITHM)

    return {"Token":token}


def is_authenticated(request:Request, db:Session):
    return "Done" 