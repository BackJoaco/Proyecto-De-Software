from sqlalchemy import Table, Column, Integer, ForeignKey
from src.core.database import Base

role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column("role_id", Integer, ForeignKey("roles.id"), primary_key=True),
    Column("permission_id", Integer, ForeignKey("permissions.id"), primary_key=True)
)

# Tabla intermedia para relación muchos a muchos (Site <-> Tag)
site_tags = Table(
    "site_tags",
    Base.metadata,
    Column("site_id", Integer, ForeignKey("sites.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)

# Tabla intermedia para relación muchos a muchos (Site <-> User) - favoritos
user_favorite_sites = Table(
    "user_favorite_sites",
    Base.metadata,
    Column("public_user_id", Integer, ForeignKey("usuarios_publicos.id", ondelete="CASCADE"), primary_key=True),
    Column("site_id", Integer, ForeignKey("sites.id", ondelete="CASCADE"), primary_key=True),
)