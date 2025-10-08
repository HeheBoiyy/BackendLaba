from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import db_helper, Cuisine
from pydantic import BaseModel

router = APIRouter(
    tags=["Cuisine"],
    prefix="/cuisines",
)


class CuisineRead(BaseModel):
    id: int
    name: str

    class Config:
        orm_mode = True


class CuisineCreate(BaseModel):
    name: str


@router.get("", response_model=list[CuisineRead])
async def index(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    cuisines = await session.scalars(select(Cuisine).order_by(Cuisine.id))
    return cuisines.all()


@router.get("/{id}", response_model=CuisineRead)
async def show(
    id: int,
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    cuisine = await session.get(Cuisine, id)
    if not cuisine:
        raise HTTPException(status_code=404, detail="Кухня не найдена")
    return cuisine


@router.post("", response_model=CuisineRead, status_code=status.HTTP_201_CREATED)
async def store(
    data: CuisineCreate,
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    cuisine = Cuisine(**data.dict())
    session.add(cuisine)
    await session.commit()
    return cuisine


@router.put("/{id}", response_model=CuisineRead)
async def update(
    id: int,
    data: CuisineCreate,
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    cuisine = await session.get(Cuisine, id)
    if not cuisine:
        raise HTTPException(status_code=404, detail="Кухня не найдена")
    cuisine.name = data.name
    await session.commit()
    return cuisine


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def destroy(
    id: int,
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
    cuisine = await session.get(Cuisine, id)
    if not cuisine:
        raise HTTPException(status_code=404, detail="Кухня не найдена")
    await session.delete(cuisine)
    await session.commit()
