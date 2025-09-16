from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
import os
import logging

logger = logging.getLogger(__name__)
OUTPUT_DIR = "POS_LLP"

router = APIRouter(
    prefix="/files", tags=["Files"]
)  # URL will be /files/download/<filename>


@router.get("/download/{file_id}")
async def download_file(file_id: str):
    file_path = os.path.join(OUTPUT_DIR, file_id)
    abs_file_path = os.path.abspath(file_path)
    logger.info(f"Downloading file: {abs_file_path}")

    if not os.path.exists(abs_file_path):
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(
        path=abs_file_path,
        filename=file_id,
        media_type="text/plain; charset=utf-8",
    )
