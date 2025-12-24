from datetime import datetime
from sqlalchemy import String, DateTime, Integer, Table, ForeignKey, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import Base
from src.core.models.relations import site_tags




class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, index=True)
    slug: Mapped[str] = mapped_column(String(60), nullable=False, unique=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    # Relación con Site
    sites: Mapped[list["Site"]] = relationship(
       secondary=site_tags,
       back_populates="tags"
    )

    def __repr__(self) -> str:
        """Devuelve un identificador legible útil al registrar instancias."""
        return f"<Tag {self.name}>"
