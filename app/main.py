import uvicorn
from fastapi import FastAPI
from app.config import settings
from contextlib import asynccontextmanager
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.models import db_helper, Base
from app.api import router as api_router
from app.api.recipe import router as recipe_router
from app.routers.ingredient import router as ingredient_router
from app.routers.cuisine import router as cuisine_router
from app.routers.allergen import router as allergen_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with db_helper.engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    Path("static/uploads").mkdir(parents=True, exist_ok=True)

    yield
    # shutdown
    await db_helper.dispose()


main_app = FastAPI(
    lifespan=lifespan,
)


main_app.include_router(api_router)
main_app.include_router(recipe_router)
main_app.include_router(ingredient_router)
main_app.include_router(cuisine_router)
main_app.include_router(allergen_router)


# маунтим статические файлы
BASE_DIR = Path(__file__).resolve().parent
main_app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


if __name__ == "__main__":
    uvicorn.run(
        "main:main_app",
        host=settings.run.host,
        port=settings.run.port,
        reload=settings.run.reload,
    )
