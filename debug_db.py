try:
    from app.database import KumaDB
    import os
    from dotenv import load_dotenv
    load_dotenv()
    
    print(f"Testing connection to {os.getenv('DB_TYPE')}...")
    db = KumaDB()
    monitors = db.get_monitors()
    print(f"Success! Found {len(monitors)} monitors.")
except Exception as e:
    print(f"Error occurred: {type(e).__name__}")
    print(f"Details: {str(e)}")
    import traceback
    traceback.print_exc()
