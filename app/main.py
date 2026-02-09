from fastapi import FastAPI, Query, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
from app.database import KumaDB
import pandas as pd
import io
import os
from datetime import datetime, timedelta

app = FastAPI(title="Uptime Kuma Reporter")

# Initialize database handler
db = KumaDB()

@app.get("/api/monitors")
async def get_monitors():
    try:
        return db.get_monitors()
    except Exception as e:
        print(f"Error in get_monitors: {e}")
        raise HTTPException(status_code=500, detail=f"Database Error: {str(e)}")

@app.get("/api/downtime")
async def get_downtime(
    monitor_id: int = Query(None),
    days: int = Query(30)
):
    try:
        data = db.get_downtime_data(monitor_id, days)
        # Convert datetime objects to strings for JSON serialization
        for entry in data:
            entry['start'] = entry['start'].strftime('%Y-%m-%d %H:%M:%S')
            entry['end'] = entry['end'].strftime('%Y-%m-%d %H:%M:%S') if entry['end'] else None
        return data
    except Exception as e:
        print(f"Error in get_downtime: {e}")
        raise HTTPException(status_code=500, detail=f"Database Error: {str(e)}")

@app.get("/api/trends")
async def get_trends(
    monitor_id: int = Query(None),
    days: int = Query(30)
):
    try:
        return db.get_daily_trends(monitor_id, days)
    except Exception as e:
        print(f"Error in get_trends: {e}")
        raise HTTPException(status_code=500, detail=f"Database Error: {str(e)}")

@app.get("/api/export/csv")
async def export_csv(
    monitor_id: int = Query(None),
    days: int = Query(30)
):
    try:
        data = db.get_downtime_data(monitor_id, days)
        if not data:
            return {"message": "No data found for the selected period"}
        
        df = pd.DataFrame(data)
        
        # Format for CSV
        df['start'] = df['start'].dt.strftime('%Y-%m-%d %H:%M:%S')
        df['end'] = df['end'].dt.strftime('%Y-%m-%d %H:%M:%S')
        df['duration_formatted'] = df['duration_seconds'].apply(lambda x: str(timedelta(seconds=int(x))))
        
        stream = io.StringIO()
        df.to_csv(stream, index=False)
        
        response = StreamingResponse(
            iter([stream.getvalue()]),
            media_type="text/csv"
        )
        filename = f"downtime_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        response.headers["Content-Disposition"] = f"attachment; filename={filename}"
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Mount static files for the frontend
app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
