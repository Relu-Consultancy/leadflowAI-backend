import logging
import threading
from app.services.google_auth import get_sheets_service

logger = logging.getLogger(__name__)

class SheetsService:
    def __init__(self):
        self.lock = threading.Lock()
        try:
            self.service = get_sheets_service()
        except FileNotFoundError as e:
            logger.warning(f"Sheets Service initialization failed: {e}")
            self.service = None

    def get_sheet_records_count(self, spreadsheet_id: str, range_name: str) -> int:
        """
        Gets the total number of records for a specific sheet range.
        E.g., range_name = 'sheet1!A:A' or 'Enriched!A:A'
        """
        if not self.service:
            # Mock Data
            if "Enriched" in range_name:
                return 45 # Mock enriched count
            return 100 # Mock totally count

        with self.lock:
            try:
                result = self.service.spreadsheets().values().get(
                    spreadsheetId=spreadsheet_id,
                    range=range_name
                ).execute()
                
                num_rows = len(result.get('values', []))
                # Assuming row 1 is headers, we might subtract 1, but we return raw counts here
                return num_rows
            except Exception as e:
                logger.error(f"Error reading range {range_name} from sheet {spreadsheet_id}: {e}")
                return 0

    def get_sheet_data(self, spreadsheet_id: str, range_name: str) -> list:
        """
        Retrieves fully detailed rows from the sheet for visualization/stats.
        range_name could be 'Enriched'
        """
        if not self.service:
            # Mock Data
            return [
                ["ID", "Name", "Status", "Enrichment_Score"],
                ["1", "John Doe", "Enriched", "85"],
                ["2", "Jane Smith", "Enriched", "90"]
            ]

        with self.lock:
            try:
                result = self.service.spreadsheets().values().get(
                    spreadsheetId=spreadsheet_id,
                    range=range_name
                ).execute()
                
                return result.get('values', [])
            except Exception as e:
                logger.error(f"Error reading data for {range_name} from sheet {spreadsheet_id}: {e}")
                return []
