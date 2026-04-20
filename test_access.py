import sys
sys.path.append(r"e:\LeadFlowAI\leadflowAI_backend")
from app.services.sheets_service import SheetsService
from app.core.config import settings

def run():
    ss = SheetsService()
    # Need to reload settings to get the new ID from .env
    # We'll just hardcode it for the test once to be 100% sure
    master_db_id = "1plqfw9DAwDZtj12Wv500ciN41NFWfaNYG9rdZBhjjq0"
    print(f"Verifying Master Database: {master_db_id}")
    try:
        data = ss.get_sheet_data(master_db_id, range_name="A:B")
        print(f"SUCCESS! Rows: {len(data)}")
        for row in data:
            print(f"  {row}")
    except Exception as e:
        print(f"FAILURE: {e}")

if __name__ == "__main__":
    run()
