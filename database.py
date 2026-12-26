import sqlite3
import pandas as pd
from datetime import datetime, timezone

DB_NAME = "grid_history.db"

def init_db():
    """Creates the database table if it doesn't exist yet."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS carbon_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            region TEXT NOT NULL,
            carbon_intensity INTEGER NOT NULL,
            rating TEXT NOT NULL,
            wind_perc REAL,
            solar_perc REAL,
            gas_perc REAL
        )
    """)
    conn.commit()
    conn.close()

def log_reading(region, carbon, rating, gen_mix):
    """Saves a new grid reading into the database."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Extract wind, solar, and gas percentages safely
    mix_dict = {item["fuel"]: item["perc"] for item in gen_mix}
    wind = mix_dict.get("wind", 0.0)
    solar = mix_dict.get("solar", 0.0)
    gas = mix_dict.get("gas", 0.0)
    
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute("""
        INSERT INTO carbon_logs (timestamp, region, carbon_intensity, rating, wind_perc, solar_perc, gas_perc)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (now_str, region, carbon, rating, wind, solar, gas))
    
    conn.commit()
    conn.close()

def get_recent_logs(limit=20):
    """Fetches the most recent logged readings as a Pandas DataFrame."""
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query(
        f"SELECT timestamp, region, carbon_intensity, rating, wind_perc, gas_perc FROM carbon_logs ORDER BY id DESC LIMIT {limit}",
        conn
    )
    conn.close()
    return df
