from src.core.database import db
from src.core.models.category import Category

def list_categories():
    return db.session.query(Category).all()

def get_category_by_id(cat_id: int):
    return db.session.get(Category, cat_id)

def exists(cat_id: int):
    if get_category_by_id(cat_id):
        return True
    else:
        return False

def create_category(name):
    new_category = Category(name=name)
    db.session.add(new_category)
    db.session.commit()
    return new_category

def delete_category(category_id):
    category = db.session.query(Category).get(category_id)
    if category:
        db.session.delete(category)
        db.session.commit()
        return True
    return False