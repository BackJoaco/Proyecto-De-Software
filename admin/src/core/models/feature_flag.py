from src.core.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
from src.core.models.relations import role_permissions
from datetime import datetime

class FeatureFlag(Base):
    __tablename__ = 'feature_flags'

    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name : Mapped[str] = mapped_column(unique=True, nullable=False)
    description : Mapped[str] = mapped_column(nullable=True)
    enabled : Mapped[bool] = mapped_column(default=False, nullable=False)
    message : Mapped[str] = mapped_column(nullable=True)
    last_modified_user : Mapped[str] = mapped_column(nullable=False)
    last_modified_date : Mapped[datetime] = mapped_column(default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<FeatureFlag {self.name}>'
