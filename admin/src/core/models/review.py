from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.database import Base


class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    site_id: Mapped[int] = mapped_column(ForeignKey("sites.id"), nullable=False)
    public_user_id: Mapped[int] = mapped_column(
        "user_id", ForeignKey("usuarios_publicos.id"), nullable=False
    )

    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)
    rejection_reason: Mapped[str | None] = mapped_column(String(200), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    site: Mapped["Site"] = relationship(back_populates="reviews")
    public_user: Mapped["UsuarioPublico"] = relationship(back_populates="reviews")

    __table_args__ = (
        CheckConstraint("rating BETWEEN 1 AND 5", name="ck_reviews_rating_range"),
        CheckConstraint(
            "status IN ('pending','approved','rejected')",
            name="ck_reviews_status_valid",
        ),
        UniqueConstraint("site_id", "user_id", name="uq_reviews_site_user"),
    )

    def __repr__(self) -> str:
        """Devuelve una representacion corta util para depurar en logs."""
        return (
            f"<Review site_id={self.site_id} public_user_id={self.public_user_id} "
            f"rating={self.rating} status={self.status}>"
        )
