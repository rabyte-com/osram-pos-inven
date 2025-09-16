from fastapi import APIRouter, UploadFile, File, HTTPException
from utils.file_utils import save_upload_file, cleanup_old_files

router = APIRouter()


@router.post("/upload-excel")
async def upload_excel(file: UploadFile = File(...)):
    return await save_upload_file(file)


@router.delete("/cleanup")
async def cleanup_files():
    return cleanup_old_files()
