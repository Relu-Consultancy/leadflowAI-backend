from fastapi import APIRouter, HTTPException
from app.services.drive_service import DriveService
from app.core.config import settings

router = APIRouter()
drive_service = DriveService()

@router.get("/")
def get_users():
    """
    Fetches the list of subfolders (considered 'Users') inside the MAIN_FOLDER_ID.
    Each user folder contains their sheet data.
    """
    main_folder_id = settings.MAIN_FOLDER_ID
    if not main_folder_id:
        # Depending on deployment logic, maybe we shouldn't fail if we fallback to mock.
        main_folder_id = "mock_main_folder_id"

    try:
        subfolders = drive_service.get_subfolders(main_folder_id)
        return {
            "status": "success",
            "total_users": len(subfolders),
            "users": subfolders
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching users: {str(e)}")

@router.get("/{folder_id}/sheets")
def get_sheets_for_user(folder_id: str):
    """
    Fetches the list of spreadsheets inside the specific user's folder.
    """
    try:
        sheets = drive_service.get_spreadsheets_in_folder(folder_id)
        return {
            "status": "success",
            "folder_id": folder_id,
            "total_sheets": len(sheets),
            "sheets": sheets
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching sheets: {str(e)}")
