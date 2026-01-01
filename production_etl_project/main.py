from etl.extract import extract_sensor_data, extract_quality_data
from etl.transform import (
    clean_sensor_data,
    standardize_data,
    join_sensor_quality,
    calculate_hourly_summary
)
from etl.load import (
    create_connection,
    create_tables,
    load_sensor_readings,
    load_quality_checks,
    load_hourly_summary
)

# EXTRACT
sensor_df = extract_sensor_data("data/sensor_data.csv")
quality_df = extract_quality_data("data/quality_data.csv")

# TRANSFORM
sensor_df = clean_sensor_data(sensor_df)
sensor_df = standardize_data(sensor_df)

joined_df = join_sensor_quality(sensor_df, quality_df)
summary_df = calculate_hourly_summary(joined_df)

# LOAD
conn = create_connection("production.db")
create_tables(conn)

load_sensor_readings(conn, sensor_df)
load_quality_checks(conn, quality_df)
load_hourly_summary(conn, summary_df)

conn.close()

print("🎉 PIPELINE ETL TERMINÉ AVEC SUCCÈS 🎉")
