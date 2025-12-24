from src.core.database import db
from src.core.models.role import Role

def list_roles():
    return db.session.query(Role).all()

def create_role(name):
    new_role = Role(name=name)
    db.session.add(new_role)
    db.session.commit()
    return new_role

def create_role(role):
    db.session.add(role)
    db.session.commit()
    return role

def delete_role(role_id):
    role = db.session.query(Role).get(role_id)
    if role:
        db.session.delete(role)
        db.session.commit()
        return True
    return False

def get_permissions_by_role(role_id):
    role = db.session.query(Role).get(role_id)
    if role:
        return role.permissions
    return []

