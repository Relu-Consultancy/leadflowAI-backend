from fastapi import APIRouter, HTTPException, Path
from typing import Optional
from app.services.drive_service import DriveService
from app.services.sheets_service import SheetsService
from app.core.config import settings

router = APIRouter()
drive_service = DriveService()
sheets_service = SheetsService()

@router.get("/{folder_id}")
def get_folder_stats(folder_id: str = Path(..., description="The Google Drive subfolder ID")):
    """
    Fetches the statistics for a specific folder/user.
    It expects to find a spreadsheet inside the folder.
    Inside the spreadsheet, compares 'sheet1' records vs 'Enriched' records.
    """
    try:
        # 1. Find the spreadsheet in the target folder
        spreadsheet = drive_service.find_spreadsheet_in_folder(folder_id)
        if not spreadsheet:
            raise HTTPException(status_code=404, detail="No spreadsheet found in this folder.")
        
        spreadsheet_id = spreadsheet.get("id")
        
        # 2. Get records from "sheet1" (Assumes raw data)
        # Getting length of column A to estimate records, and subtracting 1 for the header
        raw_original_count = sheets_service.get_sheet_records_count(spreadsheet_id, range_name="sheet1!A:A")
        original_records_count = max(0, raw_original_count - 1) if raw_original_count > 0 else 0
        
        # 3. Get records from "Enriched"
        raw_enriched_count = sheets_service.get_sheet_records_count(spreadsheet_id, range_name="Enriched!A:A")
        enriched_records_count = max(0, raw_enriched_count - 1) if raw_enriched_count > 0 else 0

        # 4. Get Processed records from "Intermediate Result"
        raw_intermediate_count = sheets_service.get_sheet_records_count(spreadsheet_id, range_name="'Intermediate Result'!A:A")
        processed_records_count = max(0, raw_intermediate_count - 1) if raw_intermediate_count > 0 else 0

        # 5. Get Sequenced records from "Enriched" matching "Sent" == "Added to Sequence"
        sequenced_records_count = 0
        enriched_data = sheets_service.get_sheet_data(spreadsheet_id, range_name="Enriched")
        if enriched_data and len(enriched_data) > 0:
            headers = enriched_data[0]
            sent_col_idx = -1
            for i, h in enumerate(headers):
                if str(h).strip().lower() == "sent":
                    sent_col_idx = i
                    break
            
            if sent_col_idx != -1:
                for row in enriched_data[1:]:
                    if len(row) > sent_col_idx:
                        if str(row[sent_col_idx]).strip() == "Added to Sequence":
                            sequenced_records_count += 1

        # 6. Return Stats
        return {
            "status": "success",
            "folder_id": folder_id,
            "spreadsheet_name": spreadsheet.get("name"),
            "spreadsheet_id": spreadsheet_id,
            "stats": {
                "total_original_records": original_records_count,
                "total_enriched_records": enriched_records_count,
                "total_processed_records": processed_records_count,
                "total_sequenced_records": sequenced_records_count,
                "enriched_ratio": round((enriched_records_count / original_records_count) * 100, 2) if original_records_count > 0 else 0
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error compiling stats: {str(e)}")


@router.get("/{folder_id}/status")
def get_sheet_status(folder_id: str = Path(..., description="The Google Drive subfolder ID")):
    """
    Fetches the status of the spreadsheet by checking the Master Database directly.
    Uses MASTER_DB_SHEET_ID from env to read the status spreadsheet.
    """
    try:
        # 1. Find the target sheet inside user's folder
        spreadsheet = drive_service.find_spreadsheet_in_folder(folder_id)
        if not spreadsheet:
            raise HTTPException(status_code=404, detail="No spreadsheet found in this folder.")
        
        spreadsheet_id = spreadsheet.get("id")
        
        # 2. Use the Master Database spreadsheet ID directly from config
        master_db_id = settings.MASTER_DB_SHEET_ID
        if not master_db_id:
            return {"status": "success", "sheet_status": "Unknown", "detail": "MASTER_DB_SHEET_ID not set"}
        
        # 3. Fetch A and B cols from Master Database (A=Spreadsheet ID, B=Status)
        db_records = sheets_service.get_sheet_data(master_db_id, range_name="A:B")
        
        sheet_status = "Unknown"  # Default if not found in DB
        
        for row in db_records:
            if len(row) >= 2:
                # Strip whitespace to guard against accidental spaces in the Google Sheet
                if str(row[0]).strip() == str(spreadsheet_id).strip():
                    sheet_status = str(row[1]).strip()
                    break
        
        return {
            "status": "success",
            "spreadsheet_id": spreadsheet_id,
            "sheet_status": sheet_status
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching sheet status: {str(e)}")
