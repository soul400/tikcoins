import sqlite3
from pathlib import Path
from src.config import settings

def run_migrations():
    db_url = settings.DATABASE_URL
    if not db_url.startswith("sqlite"):
        return
        
    db_path = db_url.replace("sqlite+aiosqlite:///", "")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    def get_columns(table_name):
        cursor.execute(f"PRAGMA table_info({table_name});")
        return [r[1] for r in cursor.fetchall()]

    alterations = [
        # (table, column, type_and_defaults)
        ("exchange_rate_providers", "success_count", "INTEGER DEFAULT 0"),
        ("exchange_rate_providers", "last_status_code", "INTEGER"),
        ("exchange_rate_providers", "latency_ms", "REAL"),
        
        ("countries", "iso_numeric", "TEXT"),
        ("countries", "subregion", "TEXT"),
        ("countries", "territory_type", "TEXT DEFAULT 'Sovereign State'"),
        ("countries", "status", "TEXT DEFAULT 'Active'"),
        
        ("currencies", "minor_unit", "INTEGER DEFAULT 2"),
        ("currencies", "symbol", "TEXT"),
        ("currencies", "is_historical", "BOOLEAN DEFAULT 0"),
        
        ("official_exchange_rates", "observed_at", "TIMESTAMP"),
        ("official_exchange_rates", "raw_payload_json", "TEXT"),
        
        ("parallel_exchange_rates", "observed_at", "TIMESTAMP"),
        ("parallel_exchange_rates", "raw_payload_json", "TEXT"),
        
        ("crash_alerts", "dedup_key", "TEXT"),
        ("telegram_subscribers", "is_authorized", "BOOLEAN DEFAULT 1"),
    ]

    for table, col, col_def in alterations:
        existing_cols = get_columns(table)
        if col not in existing_cols:
            print(f"Adding column {col} to {table}...")
            cursor.execute(f"ALTER TABLE {table} ADD COLUMN {col} {col_def};")

    conn.commit()
    conn.close()
    print("Migrations applied successfully.")

if __name__ == "__main__":
    run_migrations()
