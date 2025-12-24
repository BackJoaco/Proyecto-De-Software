from src.core.database import Base
from src.core.models.change_type import ChangeType
from datetime import datetime, timezone
from sqlalchemy import ForeignKey, String, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship


class SiteHistory(Base):
    __tablename__ = "site_histories"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    site_id: Mapped[int] = mapped_column(ForeignKey("sites.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    change_type_id: Mapped[int] = mapped_column(ForeignKey("change_types.id"), nullable=False)
    changed_at: Mapped[datetime] = mapped_column(nullable=False, default=lambda: datetime.now(timezone.utc))

    user: Mapped["User"] = relationship("User", back_populates="site_histories")
    site: Mapped["Site"] = relationship("Site", back_populates="site_histories")
    change_type: Mapped["ChangeType"] = relationship("ChangeType", back_populates="site_histories")

    def __repr__(self) -> str:
        return f"<SiteHistory site_id={self.site_id} user_id={self.user_id} change_type={self.change_type}>"
    