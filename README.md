# Uptime Kuma Custom Reporter

A premium reporting dashboard for Uptime Kuma, built with FastAPI and Chart.js.

## Features
- **Downtime Logs**: Process raw heartbeats into clear outage events with durations.
- **Visual Trends**: Daily downtime trends visualized with smooth line charts.
- **Flexible Filters**: Filter by specific monitor and timeframe (24h, 7d, 15d, 30d).
- **CSV Export**: Download detailed reports for single monitors or all combined.
- **Modern UI**: Sleek, glassmorphic dark theme.

## Setup Instructions

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Database Configuration**
   The application supports both **MySQL** (default) and **SQLite**.
   
   Create a `.env` file in the root directory (based on `.env.example`):
   ```env
   DB_TYPE=mysql
   DB_HOST=your_host
   DB_USER=your_user
   DB_PASSWORD=your_password
   DB_NAME=your_db_name
   ```
   
   If you prefer SQLite:
   ```env
   DB_TYPE=sqlite
   DB_PATH=kuma.db
   ```

3. **Run the Server**
   ```bash
   python -m app.main
   ```

4. **Access the Dashboard**
   Open [http://localhost:8000](http://localhost:8000) in your browser.

## Project Structure
- `app/main.py`: FastAPI application and API routes.
- `app/database.py`: SQL logic and downtime processing.
- `static/`: Frontend assets (HTML, CSS, JS).
- `requirements.txt`: Python package dependencies.
