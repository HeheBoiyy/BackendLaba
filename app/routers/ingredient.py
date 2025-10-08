from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import (
    db_helper,
    Ingredient,
    Recipe,
    Cuisine,
    RecipeAllergen,
    Allergen,
    RecipeIngredient,
)
from pydantic import BaseModel

router = APIRouter(
    tags=["Ingredient"],
    prefix="/ingredients",
)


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


class IngredientInRecipeRead(BaseModel):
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
    cuisine: CuisineRead | None = None
    allergens: list[AllergenRead] = []
    ingredients: list[IngredientInRecipeRead] = []

    class Config:
        orm_mode = True


class IngredientRead(BaseModel):
    id: int
    name: str

    class Config:
        orm_mode = True


class IngredientCreate(BaseModel):
    name: str


@router.get("", response_model=list[IngredientRead])
async def index(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    ingredients = await session.scalars(select(Ingredient).order_by(Ingredient.id))
    return ingredients.all()


@router.get("/{id}", response_model=IngredientRead)
async def show(
    id: int,
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    ingredient = await session.get(Ingredient, id)
    if not ingredient:
        raise HTTPException(status_code=404, detail="Ингредиент не найден")
    return ingredient


@router.post("", response_model=IngredientRead, status_code=status.HTTP_201_CREATED)
async def store(
    data: IngredientCreate,
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    ingredient = Ingredient(**data.dict())
    session.add(ingredient)
    await session.commit()
    return ingredient


@router.put("/{id}", response_model=IngredientRead)
async def update(
    id: int,
    data: IngredientCreate,
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    ingredient = await session.get(Ingredient, id)
    if not ingredient:
        raise HTTPException(status_code=404, detail="Ингредиент не найден")
    ingredient.name = data.name
    await session.commit()
    return ingredient


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def destroy(
    id: int,
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    ingredient = await session.get(Ingredient, id)
    if not ingredient:
        raise HTTPException(status_code=404, detail="Ингредиент не найден")
    await session.delete(ingredient)
    await session.commit()


# Меганереальная функция 3000 про макс


@router.get("/{id}/recipes", response_model=list[RecipeRead])
async def get_recipes_by_ingredient(
    id: int,
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    # Проверяем, что ингредиент существует
    ingredient = await session.get(Ingredient, id)
    if not ingredient:
        raise HTTPException(status_code=404, detail="Ингредиент не найден")

    # Ищем все записи из recipe_ingredients по этому ингредиенту
    stmt_links = select(RecipeIngredient).where(RecipeIngredient.ingredient_id == id)
    recipe_ingredients = (await session.scalars(stmt_links)).all()
    if not recipe_ingredients:
        return []

    recipe_ids = [ri.recipe_id for ri in recipe_ingredients]

    # Получаем рецепты
    stmt_recipes = select(Recipe).where(Recipe.id.in_(recipe_ids))
    recipes = (await session.scalars(stmt_recipes)).all()

    # Собираем данные вручную
    result = []
    for recipe in recipes:
        # cuisine
        cuisine = await session.get(Cuisine, recipe.cuisine_id)

        # allergens
        stmt_allergens = (
            select(Allergen)
            .join(RecipeAllergen, RecipeAllergen.allergen_id == Allergen.id)
            .where(RecipeAllergen.recipe_id == recipe.id)
        )
        allergens = (await session.scalars(stmt_allergens)).all()

        # ingredients (включая quantity и measurement)
        stmt_ing = select(RecipeIngredient).where(
            RecipeIngredient.recipe_id == recipe.id
        )
        recipe_ing = (await session.scalars(stmt_ing)).all()

        ingredients_data = [
            {
                "id": ri.ingredient_id,
                "quantity": ri.quantity,
                "measurement": ri.measurement,
            }
            for ri in recipe_ing
        ]

        result.append(
            {
                "id": recipe.id,
                "title": recipe.title,
                "description": recipe.description,
                "cooking_time": recipe.cooking_time,
                "difficulty": recipe.difficulty,
                "cuisine": cuisine and {"id": cuisine.id, "name": cuisine.name},
                "allergens": [{"id": a.id, "name": a.name} for a in allergens],
                "ingredients": ingredients_data,
            }
        )
    # о чудо, получаем огромный ответ
    return result
