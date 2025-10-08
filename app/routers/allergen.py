from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import db_helper, Allergen
from pydantic import BaseModel

router = APIRouter(
    tags=["Allergen"],
    prefix="/allergens",
)

class AllergenRead(BaseModel):
    id: int
    name: str
    class Config:
        orm_mode = True

class AllergenCreate(BaseModel):
    name: str

@router.get("", response_model=list[AllergenRead])
async def index(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    allergens = await session.scalars(select(Allergen).order_by(Allergen.id))
    return allergens.all()

@router.get("/{id}", response_model=AllergenRead)
async def show(
    id: int,
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    allergen = await session.get(Allergen, id)
    if not allergen:
        raise HTTPException(status_code=404, detail="Аллерген не найден")
    return allergen

@router.post("", response_model=AllergenRead, status_code=status.HTTP_201_CREATED)
async def store(
    data: AllergenCreate,
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    allergen = Allergen(**data.dict())
    session.add(allergen)
    await session.commit()
    return allergen

@router.put("/{id}", response_model=AllergenRead)
async def update(
    id: int,
    data: AllergenCreate,
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    allergen = await session.get(Allergen, id)
    if not allergen:
        raise HTTPException(status_code=404, detail="Аллерген не найден")
    allergen.name = data.name
    await session.commit()
    return allergen

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def destroy(
    id: int,
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    allergen = await session.get(Allergen, id)
    if not allergen:
        raise HTTPException(status_code=404, detail="Аллерген не найден")
    await session.delete(allergen)
    await session.commit()
