from pydantic import BaseModel
from typing import Optional


class ScriptRequest(BaseModel):
    category: str
    script: str
    start_date: str
    end_date: str
    excel_file_id: str


class ScriptResponse(BaseModel):
    success: bool
    message: str
    output_file_id: Optional[str] = None
    download_url: Optional[str] = None
