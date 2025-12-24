from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase

db = SQLAlchemy()

def init_app(app):

    db.init_app(app)

    return db

def reset_db():
    print("Resetting database...")
    from src.core.models.change_type import ChangeType # noqa: F401
    from src.core.models.permission import Permission # noqa: F401
    from src.core.models.role import Role # noqa: F401
    from src.core.models.user import User # noqa: F401
    from src.core.models.category import Category # noqa: F401
    from src.core.models.conservation_state import ConservationState # noqa: F401
    from src.core.models.site import Site # noqa: F401
    from src.core.models.tag import Tag # noqa: F401
    from src.core.models.site_history import SiteHistory # noqa: F401
    from src.core.models.feature_flag import FeatureFlag # noqa: F401
    from src.core.models.review import Review # noqa: F401
    from src.core.models.relations import role_permissions # noqa: F401
    from src.core.models.site_image import SiteImage
    from src.core.models.public_user import UsuarioPublico # noqa: F401
    Base.metadata.drop_all(bind=db.engine)
    Base.metadata.create_all(bind=db.engine)
    print("Database reset complete.")

def seed_db():
    print("Seeding database...")
    from src.core import seeds
    from src.core import seed_sites
    seeds.run()
    seed_sites.run()
    print("Database seeded.")

class Base(DeclarativeBase):
    pass