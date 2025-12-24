from src.core.database import db
from src.core.models.change_type import ChangeType

def list_change_types():
    return db.session.query(ChangeType).all()
def create_change_type(name):
    new_type = ChangeType(name=name)
    db.session.add(new_type)
    db.session.commit()
    return new_type
def delete_change_type(type_id):
    change_type = db.session.get(ChangeType, type_id)
    if change_type:
        db.session.delete(change_type)
        db.session.commit()
        return True
    return False