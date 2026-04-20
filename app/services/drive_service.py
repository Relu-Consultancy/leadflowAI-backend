import logging
import threading
from app.services.google_auth import get_drive_service

logger = logging.getLogger(__name__)

class DriveService:
    def __init__(self):
        self.lock = threading.Lock()
        # Allow testing without actual credentials by wrapping in try-except
        try:
            self.service = get_drive_service()
        except FileNotFoundError as e:
            logger.warning(f"Drive Service initialization failed: {e}")
            self.service = None

    def get_subfolders(self, parent_folder_id: str) -> list:
        """
        Retrieves all subfolders within a specific parent Google Drive folder.
        """
        if not self.service:
            # Mock Data fallback for testing without credentials
            return [
                {"id": "mock_folder_1", "name": "User_Folder_A"},
                {"id": "mock_folder_2", "name": "User_Folder_B"}
            ]

        with self.lock:
            try:
                query = f"'{parent_folder_id}' in parents and mimeType='application/vnd.google-apps.folder' and trashed=false"
                results = self.service.files().list(
                    q=query,
                    spaces='drive',
                    fields='nextPageToken, files(id, name)',
                    pageSize=1000
                ).execute()
                
                folders = results.get('files', [])
                return folders
            except Exception as e:
                logger.error(f"Error fetching subfolders from Drive: {e}")
                raise e

    def find_spreadsheet_in_folder(self, folder_id: str) -> dict:
        """
        Given a folder_id, finds a single Google Spreadsheet inside it.
        Returns the dict mapping id, name.
        """
        if not self.service:
            # Mock Fallback
            return {"id": f"mock_sheet_for_{folder_id}", "name": "DataSheet"}

        with self.lock:
            try:
                query = f"'{folder_id}' in parents and mimeType='application/vnd.google-apps.spreadsheet' and trashed=false"
                results = self.service.files().list(
                    q=query,
                    spaces='drive',
                    fields='files(id, name)',
                    pageSize=1
                ).execute()
                
                files = results.get('files', [])
                if files:
                    return files[0]
                return {}
            except Exception as e:
                logger.error(f"Error fetching spreadsheet in folder {folder_id}: {e}")
                raise e

    def find_spreadsheet_by_name(self, name: str) -> dict:
        """
        Finds a spreadsheet globally by name.
        """
        if not self.service:
            # Mock Fallback
            return {"id": f"mock_sheet_{name.replace(' ', '_')}", "name": name}

        with self.lock:
            try:
                # Broadened query to ensure we find it anywhere the service account has access
                query = f"name='{name}' and trashed=false"
                results = self.service.files().list(
                    q=query,
                    fields='files(id, name)',
                    pageSize=1,
                    includeItemsFromAllDrives=True,
                    supportsAllDrives=True
                ).execute()
                
                files = results.get('files', [])
                if files:
                    return files[0]
                return {}
            except Exception as e:
                logger.error(f"Error fetching spreadsheet by name {name}: {e}")
                raise e

    def get_spreadsheets_in_folder(self, folder_id: str) -> list:
        """
        Given a folder_id, fetches all Google Spreadsheets inside it.
        Returns a list of dicts with id and name.
        """
        if not self.service:
            # Mock Fallback
            return [
                {"id": f"mock_sheet_1_for_{folder_id}", "name": "DataSheet_1"},
                {"id": f"mock_sheet_2_for_{folder_id}", "name": "DataSheet_2"}
            ]

        with self.lock:
            try:
                query = f"'{folder_id}' in parents and mimeType='application/vnd.google-apps.spreadsheet' and trashed=false"
                results = self.service.files().list(
                    q=query,
                    spaces='drive',
                    fields='files(id, name)',
                    pageSize=100
                ).execute()
                
                return results.get('files', [])
            except Exception as e:
                logger.error(f"Error fetching spreadsheets for folder {folder_id}: {e}")
                raise e
