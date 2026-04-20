import sys
sys.path.append(r"e:\LeadFlowAI\leadflowAI_backend")
from app.services.drive_service import DriveService

def run():
    ds = DriveService()
    try:
        print("Listing all files visible to Service Account:")
        results = ds.service.files().list(
            q="trashed=false",
            fields="files(id, name, mimeType)",
            pageSize=100
        ).execute()
        files = results.get('files', [])
        for f in files:
            print(f" - [{f['id']}] {f['name']} ({f['mimeType']})")
    except Exception as e:
        print(f"FAILURE: {e}")

if __name__ == "__main__":
    run()
