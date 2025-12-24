from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import Base


class ConservationState(Base):
    __tablename__ = "conservation_states"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    sites: Mapped[list["Site"]] = relationship(back_populates="conservation_state")

    def __repr__(self) -> str:
        return f"<ConservationState {self.name}>" 
