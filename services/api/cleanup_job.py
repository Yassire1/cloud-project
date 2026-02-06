import os
import time
from datetime import datetime
from dotenv import load_dotenv
from storage import delete_old_blobs

load_dotenv()

def run_cleanup():
    """Run the cleanup job continuously."""
    print(f"[{datetime.utcnow()}] Starting cleanup job...")
    
    while True:
        try:
            deleted_count = delete_old_blobs(hours=1)
            print(f"[{datetime.utcnow()}] Deleted {deleted_count} old blob(s)")
        except Exception as e:
            print(f"[{datetime.utcnow()}] Error during cleanup: {str(e)}")
        
        # Run every 30 minutes
        time.sleep(1800)

if __name__ == "__main__":
    run_cleanup()
