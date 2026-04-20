import os
from pathlib import Path
from google.oauth2 import service_account
from googleapiclient.discovery import build
from app.core.config import settings, ROOT_DIR

def get_google_credentials():
    """
    Load Google Service Account credentials.
    In a real app, ensure the service account JSON is available or passed via Env Vars.
    """
    cred_path = ROOT_DIR / settings.GOOGLE_CREDENTIALS_FILE
    
    if not cred_path.exists():
        # We can handle or warn here if the credentials aren't found.
        # This will fail fast if credentials are not configured.
        raise FileNotFoundError(f"Missing Google Credentials file at: {cred_path}")

    scopes = [
        "https://www.googleapis.com/auth/drive.readonly",
        "https://www.googleapis.com/auth/spreadsheets.readonly"
    ]

    creds = service_account.Credentials.from_service_account_file(
        str(cred_path), scopes=scopes
    )
    return creds

def get_drive_service():
    creds = get_google_credentials()
    return build('drive', 'v3', credentials=creds)

def get_sheets_service():
    creds = get_google_credentials()
    return build('sheets', 'v4', credentials=creds)
