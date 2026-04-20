import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parent.parent.parent

class Settings(BaseSettings):
    PROJECT_NAME: str = "Leadflow AI Backend - Sheets Monitor"
    
    # Server Config
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    ENVIRONMENT: str = "development"
    
    # Google API Config
    GOOGLE_CREDENTIALS_FILE: str = "service-account.json"
    MAIN_FOLDER_ID: str = ""
    CONFIG_FOLDER_ID: str = ""
    MASTER_DB_SHEET_ID: str = ""

    model_config = SettingsConfigDict(
        env_file=str(ROOT_DIR / ".env"), 
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
