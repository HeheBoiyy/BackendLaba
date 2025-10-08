from fastapi import APIRouter, Query, Path, Form
from typing import Union, Annotated, Literal
from app.config import settings
from pydantic import BaseModel, Field

# Query Parameters and String Validations and Body


class Item(BaseModel):
    name: str
    description: Union[str, None] = None
    price: float
    tax: Union[float, None] = None


router = APIRouter(
    tags=["Test"],
    prefix=settings.url.test,
)


@router.post("/items/")
async def create_item(item: Item):
    item_dict = item.dict()
    if item.tax is not None:
        price_with_tax = item.price + item.tax
        item_dict.update({"price_with_tax": price_with_tax})
    return item_dict


@router.put("/items/{item_id}")
async def update_item(item_id: int, item: Item, q: Union[str, None] = None):
    result = {"item_id": item_id, **item.dict()}
    if q:
        result.update({"q": q})
    return result


@router.get("/items/")
async def read_items(q: Annotated[str | None, Query(max_length=50)] = None):
    results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
    if q:
        results.update({"q": q})
    return results


@router.get("/itemswithfixedquery/")
async def read_itemswithfixedquery(
    q: Annotated[
        str | None, Query(min_length=3, max_length=50, pattern="^fixedquery$")
    ] = None,
):
    results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
    if q:
        results.update({"q": q})
    return results


@router.get("/itemswithdefault/")
async def read_itemswithdefault(q: Annotated[str, Query(min_length=3)] = "fixedquery"):
    results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
    if q:
        results.update({"q": q})
    return results


@router.get("/itemsmultiple/")
async def read_itemsmultiple(q: Annotated[list, Query()] = []):
    query_items = {"q": q}
    return query_items


@router.get("/itemswithdescription/")
async def read_itemswithdescription(
    q: Annotated[
        str | None,
        Query(
            title="Query string",
            description="Query string for the items to search in the database that have a good match",
            min_length=3,
        ),
    ] = None,
):
    results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
    if q:
        results.update({"q": q})
    return results


# Path-параметры и валидация числовых данных
@router.get("/itemswithpath/{item_id}")
async def read_itemswithpath(
    item_id: Annotated[int, Path(title="The ID of the item to get")],
    q: Annotated[str | None, Query(alias="item-query")] = None,
):
    results = {"item_id": item_id}
    if q:
        results.update({"q": q})
    return results


@router.get("/itemsge/{item_id}")
async def read_itemsge(
    item_id: Annotated[int, Path(title="The ID of the item to get", ge=1)], q: str
):
    results = {"item_id": item_id}
    if q:
        results.update({"q": q})
    return results


# Модели query-Параметров


class FilterParams(BaseModel):
    limit: int = Field(100, gt=0, le=100)
    offset: int = Field(0, ge=0)
    order_by: Literal["created_at", "updated_at"] = "created_at"
    tags: list[str] = []


@router.get("/itemswithquerymodel/")
async def read_items_2(filter_query: Annotated[FilterParams, Query()]):
    return filter_query


# Данные формы
@router.post("/login/")
async def login_1(username: Annotated[str, Form()], password: Annotated[str, Form()]):
    return {"username": username}


# Модели формы
class FormData(BaseModel):
    username: str
    password: str
    model_config = {"extra": "forbid"}


@router.post("/loginwithmodel/")
async def login(data: Annotated[FormData, Form()]):
    return data
