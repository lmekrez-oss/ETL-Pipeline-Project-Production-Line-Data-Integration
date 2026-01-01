import sqlite3


def create_connection(db_path="production.db"):
    return sqlite3.connect(db_path)


def create_tables(conn):
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sensor_readings (
        record_id TEXT PRIMARY KEY,
        timestamp DATETIME,
        line_id TEXT,
        machine_id TEXT,
        temperature REAL,
        pressure REAL,
        vibration REAL,
        power REAL,
        data_quality TEXT
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS quality_checks (
        check_id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME,
        line_id TEXT,
        machine_id TEXT,
        result TEXT,
        defect_type TEXT
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS hourly_summary (
        summary_id INTEGER PRIMARY KEY AUTOINCREMENT,
        hour DATETIME,
        line_id TEXT,
        machine_id TEXT,
        avg_temperature REAL,
        min_temperature REAL,
        max_temperature REAL,
        avg_pressure REAL,
        avg_vibration REAL,
        total_checks INTEGER,
        defect_count INTEGER,
        defect_rate REAL
    );
    """)

    conn.commit()


def load_sensor_readings(conn, df):
    df = df.copy()

    # Handle power column (may not exist)
    if 'power' not in df.columns:
        if 'energy_consumption' in df.columns:
            df['power'] = df['energy_consumption']
        else:
            df['power'] = None

    df_to_load = df[[
        'record_id',
        'timestamp',
        'line_id',
        'machine_id',
        'temperature',
        'pressure',
        'vibration',
        'power',
        'data_quality'
    ]]

    df_to_load.to_sql(
        'sensor_readings',
        conn,
        if_exists='append',
        index=False
    )



def load_quality_checks(conn, df):
    df_to_load = df[[
        'timestamp', 'line_id', 'machine_id', 'result'
    ]].copy()

    df_to_load['defect_type'] = None

    df_to_load.to_sql(
        'quality_checks',
        conn,
        if_exists='append',
        index=False
    )


def load_hourly_summary(conn, df):
    df.to_sql(
        'hourly_summary',
        conn,
        if_exists='append',
        index=False
    )
