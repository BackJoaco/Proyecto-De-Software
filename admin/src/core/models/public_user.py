from datetime import datetime

from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.database import Base


class UsuarioPublico(Base):
    __tablename__ = "usuarios_publicos"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(unique=True, nullable=False)
    name: Mapped[str] = mapped_column(nullable=False)
    picture: Mapped[str] = mapped_column(nullable=True)
    inserted_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow, onupdate=datetime.utcnow
    )
    favorite_sites: Mapped[list["Site"]] = relationship(secondary="user_favorite_sites", back_populates="favorited_by_users")

    reviews: Mapped[list["Review"]] = relationship(
        "Review", back_populates="public_user"
    )

    def __repr__(self) -> str:
        return f"<UsuarioPublico {self.email}>"
