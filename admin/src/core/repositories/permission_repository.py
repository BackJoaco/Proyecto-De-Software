from src.core.database import db
from src.core.models.permission import Permission
from src.core.models.role import Role

def list_permissions():
    return db.session.query(Permission).all()

def create_permission(name):
    new_permission = Permission(name=name)
    db.session.add(new_permission)
    db.session.commit()
    return new_permission

def delete_permission(permission_id):
    permission = db.session.get(Permission, permission_id)
    if permission:
        db.session.delete(permission)
        db.session.commit()
        return True
    return False

def add_permission_to_role(permission_name, role_name):
    role = db.session.query(Role).filter_by(name=role_name).first()
    permission = db.session.query(Permission).filter_by(name=permission_name).first()
    if not role:
       print("Role not found")
       return False
    if not permission:
        print("Permission not found")
        return False
    if permission in role.permissions:
        print("Permission already assigned to role")
        return False
    role.permissions.append(permission)
    db.session.commit()
    return True
    