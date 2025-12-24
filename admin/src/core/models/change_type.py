from src.core.database import Base
from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

class ChangeType(Base):
    __tablename__ = "change_types"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    site_histories: Mapped[list["SiteHistory"]] = relationship(back_populates="change_type")

    def __repr__(self) -> str:
        return f"<ChangeType name={self.name}>"