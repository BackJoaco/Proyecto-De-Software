from datetime import date, datetime
from sqlalchemy import String, Text, Date, Boolean, Integer, Float, ForeignKey, CheckConstraint, DateTime, select, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.ext.hybrid import hybrid_property
from src.core.database import Base
from src.core.models.relations import site_tags
from geoalchemy2 import Geometry

class Site(Base):
    __tablename__ = "sites"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    short_description: Mapped[str] = mapped_column(String(280), nullable=False)
    full_description: Mapped[str] = mapped_column(Text, nullable=False)

    city: Mapped[str] = mapped_column(String(100), nullable=False)
    province: Mapped[str] = mapped_column(String(100), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    location: Mapped[str] = mapped_column(Geometry(geometry_type='POINT', srid=4326), nullable=False)

    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), nullable=False)
    conservation_state_id: Mapped[int] = mapped_column(ForeignKey("conservation_states.id"), nullable=False)

    category: Mapped["Category"] = relationship(back_populates="sites")
    conservation_state: Mapped["ConservationState"] = relationship(back_populates="sites")
    site_histories: Mapped[list["SiteHistory"]] = relationship("SiteHistory", back_populates="site")
    reviews: Mapped[list["Review"]] = relationship("Review", back_populates="site") #new_etapa2

    inauguration_year: Mapped[int] = mapped_column(Integer, nullable=False)
    registration_date: Mapped[date] = mapped_column(Date, nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    visible: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    view_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # 👇 relación muchos-a-muchos de tags
    tags: Mapped[list["Tag"]] = relationship(
        secondary=site_tags,
        back_populates="sites",
        lazy="selectin",   # opcional
    )

    favorited_by_users: Mapped[list["UsuarioPublico"]] = relationship(secondary="user_favorite_sites", back_populates="favorite_sites")

    images: Mapped[list["SiteImage"]] = relationship(
        "SiteImage", 
        back_populates="site",
        lazy="selectin",
        order_by="SiteImage.sort_order", # Opcional, para ordenar por defecto
        cascade="all, delete-orphan"     # Para borrar imágenes al borrar el sitio
    )
    
    @hybrid_property
    def average_rating(self) -> float:
        approved_reviews = [r for r in self.reviews if r.status == "approved"]
        if not approved_reviews:
            return 0.0
        total = sum(review.rating for review in approved_reviews)
        return total / len(approved_reviews)

    @average_rating.expression
    def average_rating(cls):
        from src.core.models.review import Review
        return (
            select(func.avg(Review.rating))
            .where(
                Review.site_id == cls.id,
                Review.status == "approved"      
            )
            .correlate(cls)
            .scalar_subquery()
        )
    
    @hybrid_property
    def reviews_count(self) -> int:
        return len([r for r in self.reviews if r.status == "approved"])

    @reviews_count.expression
    def reviews_count(cls):
        from src.core.models.review import Review
        return (
            select(func.count(Review.id))
            .where(
                Review.site_id == cls.id,
                Review.status == "approved"
            )
            .correlate(cls)
        .   scalar_subquery()
        )
    
    @hybrid_property
    def favorite_count(self) -> int:
        return len(self.favorited_by_users)
    
    @favorite_count.expression
    def favorite_count(cls):
        from src.core.models.relations import user_favorite_sites
        return (
        select(func.coalesce(func.count(user_favorite_sites.c.public_user_id), 0))
        .where(user_favorite_sites.c.site_id == cls.id)
        .correlate(cls)
        .scalar_subquery()
        )
    
    __table_args__ = (
        CheckConstraint("latitude IS NULL OR latitude BETWEEN -90 AND 90", name="ck_lat"),
        CheckConstraint("longitude IS NULL OR longitude BETWEEN -180 AND 180", name="ck_lon"),
    ) 

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "short_description": self.short_description,
            "description": self.full_description,
            "city": self.city,
            "province": self.province,
            "country": "AR",
            "lat": self.latitude,
            "long": self.longitude,
            "tags": [tag.name for tag in self.tags],
            "state_of_conservation": self.conservation_state.name,
            "inserted_at": self.registration_date,
            "updated_at": self.deleted_at if self.deleted_at else None,
        }

    def __repr__(self) -> str:
        return f"<Site {self.name}>"
