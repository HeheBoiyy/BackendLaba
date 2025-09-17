from fastapi import (
    APIRouter,
)
from typing import Annotated, Literal
from fastapi import Query
from fastapi.responses import HTMLResponse
from fastapi import UploadFile, File, HTTPException
from pathlib import Path
import uuid

router = APIRouter(
    tags=["Queries"],
)

@router.get("/byformat/")
async def by_format(format: Annotated[Literal["json", "html"], Query()] = "json"):
    if format == "html":
        return HTMLResponse(
            content="""
            <html>
                <head><title>Format</title></head>
                <body>
                    <h1>HTML format</h1>
                    <p>This is an HTML response.</p>
                </body>
            </html>
            """
        )
    return {"message": "JSON format", "detail": "This is a JSON response."}


@router.post("/upload-image/")
async def upload_image(file: UploadFile = File(...)):
    allowed_content_types = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp"}
    if file.content_type not in allowed_content_types:
        raise HTTPException(status_code=400, detail="Неподдерживаемый тип файла!. Разрешено: PNG, JPG, WEBP")

    extension = allowed_content_types[file.content_type]
    filename = f"{uuid.uuid4().hex}{extension}"
    upload_dir = Path("static/uploads")
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / filename

    content = await file.read()
    file_path.write_bytes(content)

    url = f"/static/uploads/{filename}"
    return {"url": url}