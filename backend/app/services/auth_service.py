from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.models import User, UserSession
from app.schemas.schemas import UserCreate, UserLogin
from app.core.security import get_password_hash, verify_password, create_access_token
from datetime import datetime, timedelta, timezone

def register_user(db: Session, user_in: UserCreate) -> User:
    db_user = db.query(User).filter((User.username == user_in.username) | (User.email == user_in.email)).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username or email already registered")
    
    hashed_pwd = get_password_hash(user_in.password)
    new_user = User(
        username=user_in.username,
        email=user_in.email,
        hashed_password=hashed_pwd,
        full_name=user_in.full_name,
        is_active=True,
        is_superuser=False
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

def authenticate_user(db: Session, user_login: UserLogin) -> User:
    user = db.query(User).filter(User.username == user_login.username).first()
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    if not verify_password(user_login.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    return user

def create_user_session(db: Session, user: User, ip: str = None, user_agent: str = None) -> str:
    token = create_access_token(subject=user.username)
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)
    
    session = UserSession(
        user_id=user.id,
        token=token,
        ip_address=ip,
        user_agent=user_agent,
        expires_at=expires_at,
        is_active=True
    )
    db.add(session)
    db.commit()
    return token
