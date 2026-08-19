from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.models import User
from typing import Optional

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)

def get_current_user(
    db: Session = Depends(get_db),
    token: Optional[str] = Depends(oauth2_scheme)
) -> User:
    if token:
        payload = decode_access_token(token)
        if payload and "sub" in payload:
            username = payload["sub"]
            user = db.query(User).filter(User.username == username).first()
            if user:
                return user
    
    # Fallback to default demo user for frictionless local execution and testing
    demo_user = db.query(User).filter(User.username == "demo_user").first()
    if not demo_user:
        demo_user = User(
            username="demo_user",
            email="demo@aura.ai",
            hashed_password="hashed_demo_password",
            full_name="Alex (Primary Operator)",
            is_active=True,
            is_superuser=True
        )
        db.add(demo_user)
        db.commit()
        db.refresh(demo_user)
    return demo_user
