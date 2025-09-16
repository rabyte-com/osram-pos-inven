import os, subprocess, logging, sys
from fastapi import HTTPException
from fastapi.responses import FileResponse
from models.script_models import ScriptRequest, ScriptResponse
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SCRIPTS_DIR = "scripts"
OUTPUT_DIR = "POS_LLP"
UPLOAD_DIR = "uploads"

SCRIPT_MAPPING = {
    "POS": {"Script 1": "script1.py", "Script 2": "script2.py"},
    "Inventory": {"Script 3": "script3.py", "Script 4": "script4.py"},
}


def get_categories():
    return {
        "categories": {
            "POS": list(SCRIPT_MAPPING["POS"].keys()),
            "Inventory": list(SCRIPT_MAPPING["Inventory"].keys()),
        }
    }


def get_latest_file(directory: str) -> str | None:
    """Return the most recently modified file in a directory"""
    if not os.path.exists(directory):
        return None
    files = [
        os.path.join(directory, f)
        for f in os.listdir(directory)
        if os.path.isfile(os.path.join(directory, f))
    ]
    if not files:
        return None
    return max(files, key=os.path.getmtime)


async def execute_script_logic(request: ScriptRequest):
    if request.category not in SCRIPT_MAPPING:
        raise HTTPException(status_code=400, detail="Invalid category")

    if request.script not in SCRIPT_MAPPING[request.category]:
        raise HTTPException(
            status_code=400, detail="Invalid script for the selected category"
        )

    script_filename = SCRIPT_MAPPING[request.category][request.script]
    script_path = os.path.join(SCRIPTS_DIR, script_filename)

    # Debug logs
    current_dir = os.getcwd()
    abs_script_path = os.path.abspath(script_path)
    logger.info(f"Current working directory: {current_dir}")
    logger.info(f"Script path: {abs_script_path}")

    if not os.path.exists(abs_script_path):
        raise HTTPException(
            status_code=404,
            detail=f"Script {script_filename} not found at {abs_script_path}",
        )

    excel_path = os.path.join(UPLOAD_DIR, request.excel_file_id)
    abs_excel_path = os.path.abspath(excel_path)
    logger.info(f"Excel path: {abs_excel_path}")

    if not os.path.exists(abs_excel_path):
        raise HTTPException(
            status_code=404, detail=f"Excel file not found at {abs_excel_path}"
        )

    try:
        datetime.strptime(request.start_date, "%Y-%m-%d")
        datetime.strptime(request.end_date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(
            status_code=400, detail="Invalid date format. Use YYYY-MM-DD"
        )

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Build command (no --output_path, script handles output itself)
    cmd = [
        sys.executable,
        abs_script_path,
        "--excel_path",
        abs_excel_path,
        "--start_date",
        request.start_date,
        "--end_date",
        request.end_date,
    ]

    logger.info(f"Executing command: {' '.join(cmd)}")

    # Run script
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
        cwd=current_dir,
    )

    logger.info(f"Script return code: {result.returncode}")
    logger.info(f"Script stdout: {result.stdout}")
    if result.stderr:
        logger.warning(f"Script stderr: {result.stderr}")

    if result.returncode != 0:
        error_detail = result.stderr or result.stdout or "Unknown error"
        raise HTTPException(
            status_code=500, detail=f"Script execution failed: {error_detail}"
        )

    # Find the most recent file in POS_LLP
    latest_file = get_latest_file(OUTPUT_DIR)
    if not latest_file:
        raise HTTPException(status_code=500, detail="No output file generated")

    file_id = os.path.basename(latest_file)
    logger.info(f"Latest generated file: {latest_file}")

    return ScriptResponse(
        success=True,
        message="Script executed successfully",
        output_file_id=file_id,
        download_url=f"/files/download/{file_id}",
    )


def download_output_file(file_id: str):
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
