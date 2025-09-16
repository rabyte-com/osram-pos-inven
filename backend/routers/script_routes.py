from fastapi import APIRouter, HTTPException
from models.script_models import ScriptRequest, ScriptResponse
from utils.script_utils import (
    execute_script_logic,
    get_categories,
    download_output_file,
)

router = APIRouter()


@router.get("/categories")
async def categories():
    return get_categories()


@router.post("/execute", response_model=ScriptResponse)
async def execute_script(request: ScriptRequest):
    return await execute_script_logic(request)


# @router.get("/download/{file_id}")
# async def download_file(file_id: str):
#     return download_output_file(file_id)
