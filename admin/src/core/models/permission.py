from src.core.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
from src.core.models.relations import role_permissions

class Permission(Base):
    __tablename__ = "permissions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name : Mapped[str] = mapped_column(unique=True, nullable=False)

    roles: Mapped[list["Role"]] = relationship(back_populates="permissions", secondary=role_permissions)

    def __repr__(self) -> str:
        return f"<Permission {self.name}>"