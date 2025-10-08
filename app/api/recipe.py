from typing import Annotated
from fastapi import APIRouter, Depends, status, HTTPException
from app.models import (
    db_helper,
    Recipe,
    Cuisine,
    Allergen,
    Ingredient,
    RecipeAllergen,
    RecipeIngredient,
)
from pydantic import BaseModel
from app.config import settings
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

router = APIRouter(
    tags=["Recipes"],
    prefix=settings.url.recipes,
)

# ===========================
# Pydantic модели
# ===========================


class IngredientInRecipe(BaseModel):
    ingredient_id: int
    quantity: int
    measurement: int  # int enum (г, мл, шт)


class CuisineRead(BaseModel):
    id: int
    name: str

    class Config:
        orm_mode = True


class AllergenRead(BaseModel):
    id: int
    name: str

    class Config:
        orm_mode = True


class IngredientRead(BaseModel):
    id: int
    quantity: int
    measurement: int

    class Config:
        orm_mode = True


class RecipeRead(BaseModel):
    id: int
    title: str
    description: str
    cooking_time: int
    difficulty: int
    cuisine: CuisineRead | None
    allergens: list[AllergenRead] = []
    ingredients: list[IngredientRead] = []

    class Config:
        orm_mode = True


class RecipeCreate(BaseModel):
    title: str
    description: str
    cooking_time: int
    difficulty: int


class RecipeCreateFull(RecipeCreate):
    cuisine_id: int
    allergen_ids: list[int] = []
    ingredients: list[IngredientInRecipe] = []


# ===========================
# CRUD
# ===========================


@router.get("", response_model=list[RecipeRead])
async def index(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    stmt = select(Recipe).order_by(Recipe.id)
    recipes = (await session.scalars(stmt)).all()

    result = []
    for recipe in recipes:
        await session.refresh(recipe, ["cuisine", "allergens", "ingredients"])
        result.append(recipe)
    return result


@router.get("/{id}", response_model=RecipeRead)
async def show(
    id: int,
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    recipe = await session.get(Recipe, id)
    if not recipe:
        raise HTTPException(status_code=404, detail=f"Рецепт с id {id} не найден")

    await session.refresh(recipe, ["cuisine", "allergens", "ingredients"])
    return recipe


@router.post("", response_model=RecipeRead, status_code=status.HTTP_201_CREATED)
async def store(
    data: RecipeCreateFull,
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    # Создаём рецепт
    recipe = Recipe(
        title=data.title,
        description=data.description,
        cooking_time=data.cooking_time,
        difficulty=data.difficulty,
        cuisine_id=data.cuisine_id,
    )
    session.add(recipe)
    await session.flush()  # нужно, чтобы recipe.id уже был доступен

    # Добавляем аллергены
    for allergen_id in data.allergen_ids:
        allergen = await session.get(Allergen, allergen_id)
        if not allergen:
            raise HTTPException(
                status_code=404, detail=f"Аллерген id={allergen_id} не найден"
            )
        session.add(RecipeAllergen(recipe=recipe, allergen=allergen))

    # Добавляем ингредиенты
    for ing in data.ingredients:
        ingredient = await session.get(Ingredient, ing.ingredient_id)
        if not ingredient:
            raise HTTPException(
                status_code=404, detail=f"Ингредиент id={ing.ingredient_id} не найден"
            )
        recipe_ing = RecipeIngredient(
            recipe=recipe,
            ingredient=ingredient,
            quantity=ing.quantity,
            measurement=ing.measurement,
        )
        session.add(recipe_ing)

    await session.commit()
    await session.refresh(recipe, ["cuisine", "allergens", "ingredients"])
    return recipe
