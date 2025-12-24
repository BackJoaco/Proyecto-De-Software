from src.core.database import db, Base
from src.core.models.feature_flag import FeatureFlag
from sqlalchemy.orm import Session
from datetime import datetime

def create_feature_flag(name, description, enabled=False, last_modified_user='system_admin', message=''):
    session = Session(db.engine)
    flag = FeatureFlag(
        name=name,
        description=description,
        enabled=enabled,
        message=message,
        last_modified_user=last_modified_user,
        last_modified_date=datetime.now()
    )
    session.add(flag)
    session.commit()
    session.close()
    return flag

def get_all_feature_flags():
    session = Session(db.engine)
    flags = session.query(FeatureFlag).all()
    session.close()
    return flags

def get_feature_flag_by_name(name):
    session = Session(db.engine)
    flag = session.query(FeatureFlag).filter(FeatureFlag.name == name).first()
    session.close()
    return flag

def update_feature_flag(name, enabled=None, last_modified_user='system_admin'):
    session = Session(db.engine)
    flag = session.query(FeatureFlag).filter(FeatureFlag.name == name).first()
    if flag:
        if enabled is not None:
            flag.enabled = enabled
        flag.last_modified_user = last_modified_user
        flag.last_modified_date = datetime.now()
        session.commit()
    session.close()
    return flag

def toggle_feature_flag(name, last_modified_user='system_admin'):
    session = Session(db.engine)
    flag = session.query(FeatureFlag).filter(FeatureFlag.name == name).first()
    if flag:
        flag.enabled = not flag.enabled
        flag.last_modified_user = last_modified_user
        flag.last_modified_date = datetime.now()
        session.commit()
        enabled_status = flag.enabled  # Access before closing session
        session.close()
        return flag, enabled_status
    session.close()
    return None, None

def update_feature_flag_message(name, message, last_modified_user='system_admin'):
    session = Session(db.engine)
    flag = session.query(FeatureFlag).filter(FeatureFlag.name == name).first()
    if flag:
        flag.message = message
        flag.last_modified_user = last_modified_user
        flag.last_modified_date = datetime.now()
        session.commit()
    session.close()
    return flag
