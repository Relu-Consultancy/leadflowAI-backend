from fastapi import APIRouter, HTTPException, Path
from app.services.drive_service import DriveService
from app.services.sheets_service import SheetsService

router = APIRouter()
drive_service = DriveService()
sheets_service = SheetsService()

@router.get("/{folder_id}/enriched")
def get_visualization_data(folder_id: str = Path(..., description="The Google Drive subfolder ID")):
    """
    Fetches the detailed row information from the 'Enriched' sub-sheet
    for visualization and deeper statistics.
    """
    try:
        # 1. Find the spreadsheet
        spreadsheet = drive_service.find_spreadsheet_in_folder(folder_id)
        if not spreadsheet:
            raise HTTPException(status_code=404, detail="No spreadsheet found in this folder.")
        
        spreadsheet_id = spreadsheet.get("id")
        
        # 2. Retrieve all data from the 'Enriched' sheet
        enriched_data = sheets_service.get_sheet_data(spreadsheet_id, range_name="Enriched")
        
        return {
            "status": "success",
            "folder_id": folder_id,
            "spreadsheet_id": spreadsheet_id,
            "data": enriched_data
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching visualization data: {str(e)}")
