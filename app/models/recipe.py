from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Text, Integer, ForeignKey
from .base import Base


class Recipe(Base):
    __tablename__ = "recipes"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text)
    cooking_time: Mapped[int] = mapped_column(Integer)
    difficulty: Mapped[int] = mapped_column(Integer, default=1)

    cuisine_id: Mapped[int] = mapped_column(ForeignKey("cuisines.id"))

    # связи
    cuisine = relationship("Cuisine", back_populates="recipes")
    ingredients = relationship(
        "RecipeIngredient", back_populates="recipe", cascade="all, delete"
    )
    allergens = relationship(
        "RecipeAllergen", back_populates="recipe", cascade="all, delete"
    )

    def __repr__(self):
        return f"Recipe(id={self.id}, title={self.title})"
