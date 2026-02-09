import pandas as pd
from datetime import datetime, timedelta
import os
import sqlite3
import pymysql
from urllib.parse import quote_plus
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()

class KumaDB:
    def __init__(self):
        self.db_type = os.getenv("DB_TYPE", "sqlite").lower()
        
        if self.db_type == "mysql":
            user = os.getenv("DB_USER", "root")
            password = os.getenv("DB_PASSWORD", "")
            host = os.getenv("DB_HOST", "localhost")
            port = os.getenv("DB_PORT", "3306")
            database = os.getenv("DB_NAME", "uptime_kuma")
            encoded_password = quote_plus(password)
            self.connection_string = f"mysql+pymysql://{user}:{encoded_password}@{host}:{port}/{database}"
            self.engine = create_engine(self.connection_string)
        else:
            self.db_path = os.getenv("DB_PATH", "kuma.db")
            if not os.path.exists(self.db_path) and self.db_type == "sqlite":
                print(f"Warning: SQLite database not found at {self.db_path}")

    def get_connection(self):
        if self.db_type == "mysql":
            return self.engine.connect()
        else:
            return sqlite3.connect(self.db_path)

    def get_monitors(self):
        query_str = "SELECT id, name, type, active FROM monitor WHERE active = 1"
        with self.get_connection() as conn:
            if self.db_type == "mysql":
                from sqlalchemy import text
                return pd.read_sql_query(text(query_str), conn).to_dict(orient="records")
            else:
                return pd.read_sql_query(query_str, conn).to_dict(orient="records")

    def get_downtime_data(self, monitor_id=None, days=30):
        start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d %H:%M:%S')
        
        if self.db_type == "mysql":
            from sqlalchemy import text
            query_str = "SELECT monitor_id, status, time, msg FROM heartbeat WHERE time >= :start_date"
            params = {"start_date": start_date}
            if monitor_id:
                query_str += " AND monitor_id = :monitor_id"
                params["monitor_id"] = int(monitor_id)
            query_str += " ORDER BY monitor_id, time ASC"
            
            with self.get_connection() as conn:
                df = pd.read_sql_query(text(query_str), conn, params=params)
        else:
            query_str = f"SELECT monitor_id, status, time, msg FROM heartbeat WHERE time >= '{start_date}'"
            if monitor_id:
                query_str += f" AND monitor_id = {monitor_id}"
            query_str += " ORDER BY monitor_id, time ASC"
            
            with self.get_connection() as conn:
                df = pd.read_sql_query(query_str, conn)
        
        if df.empty:
            return []

        # Convert time to datetime objects
        df['time'] = pd.to_datetime(df['time'])
        
        results = []
        
        # Group by monitor to process each monitor's logs
        for m_id, group in df.groupby('monitor_id'):
            monitor_name = self._get_monitor_name(m_id)
            outages = []
            current_outage = None
            
            for _, row in group.iterrows():
                # Status 0 is Down, 1 is Up
                if row['status'] == 0 and current_outage is None:
                    # Start of an outage
                    current_outage = {
                        "monitor_id": int(m_id),
                        "monitor_name": monitor_name,
                        "start": row['time'],
                        "end": None,
                        "duration_seconds": 0,
                        "msg": row['msg']
                    }
                elif row['status'] == 1 and current_outage is not None:
                    # End of an outage
                    current_outage["end"] = row['time']
                    duration = (current_outage["end"] - current_outage["start"]).total_seconds()
                    current_outage["duration_seconds"] = duration
                    outages.append(current_outage)
                    current_outage = None
            
            # If still down at the end of the logs
            if current_outage is not None:
                current_outage["end"] = datetime.now()
                duration = (current_outage["end"] - current_outage["start"]).total_seconds()
                current_outage["duration_seconds"] = duration
                outages.append(current_outage)
            
            results.extend(outages)
            
        return results

    def get_daily_trends(self, monitor_id=None, days=30):
        outages = self.get_downtime_data(monitor_id, days)
        if not outages:
            return []

        df = pd.DataFrame(outages)
        # Resample by day to get total downtime per day
        df['date'] = df['start'].dt.date
        
        daily_summary = df.groupby('date')['duration_seconds'].sum().reset_index()
        daily_summary['duration_minutes'] = daily_summary['duration_seconds'] / 60
        daily_summary['date'] = daily_summary['date'].astype(str)
        
        return daily_summary.to_dict(orient="records")

    def _get_monitor_name(self, monitor_id):
        if self.db_type == "mysql":
            from sqlalchemy import text
            query = text("SELECT name FROM monitor WHERE id = :id")
            with self.get_connection() as conn:
                result = conn.execute(query, {"id": int(monitor_id)}).fetchone()
                return result[0] if result else "Unknown"
        else:
            query = "SELECT name FROM monitor WHERE id = ?"
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, (monitor_id,))
                row = cursor.fetchone()
                return row[0] if row else "Unknown"
