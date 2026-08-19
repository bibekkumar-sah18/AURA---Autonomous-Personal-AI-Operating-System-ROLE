from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.models import User, UserSetting
from app.schemas.schemas import SettingOut, SettingUpdate
from app.core.config import settings

router = APIRouter(prefix="/settings", tags=["System Settings"])

@router.get("/", response_model=List[SettingOut])
def get_settings(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    user_settings = db.query(UserSetting).filter(UserSetting.user_id == current_user.id).all()
    # Add defaults if empty
    if not user_settings:
        defaults = [
            ("ai_provider", settings.AI_PROVIDER),
            ("ai_model", settings.AI_MODEL),
            ("openai_api_base", settings.OPENAI_API_BASE),
            ("theme", "dark"),
            ("voice_enabled", "true")
        ]
        for k, v in defaults:
            st = UserSetting(user_id=current_user.id, key=k, value=v)
            db.add(st)
        db.commit()
        user_settings = db.query(UserSetting).filter(UserSetting.user_id == current_user.id).all()
    
    return user_settings

@router.post("/", response_model=SettingOut)
def update_setting(
    st_in: SettingUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    setting = db.query(UserSetting).filter(UserSetting.user_id == current_user.id, UserSetting.key == st_in.key).first()
    if not setting:
        setting = UserSetting(user_id=current_user.id, key=st_in.key, value=st_in.value)
        db.add(setting)
    else:
        setting.value = st_in.value
    
    db.commit()
    db.refresh(setting)
    
    # Dynamically apply settings to runtime config
    if st_in.key == "ai_provider":
        settings.AI_PROVIDER = st_in.value
    elif st_in.key == "ai_model":
        settings.AI_MODEL = st_in.value
    elif st_in.key == "openai_api_key":
        settings.OPENAI_API_KEY = st_in.value

    return setting
