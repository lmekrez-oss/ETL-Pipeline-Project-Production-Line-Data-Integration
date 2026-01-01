import numpy as np
import pandas as pd


def clean_sensor_data(df):
    """
    Clean and validate sensor data
    """
    df = df.copy()

    # Force IDs to string (IMPORTANT FOR JOINS)
    df['machine_id'] = df['machine_id'].astype(str)
    df['line_id'] = df['line_id'].astype(str)

    # Error codes to NaN
    df.replace([-999, -1], np.nan, inplace=True)

    # Data quality flag
    df['data_quality'] = 'good'

    # Validation ranges
    ranges = {
        'temperature': (0, 150),
        'pressure': (0, 10),
        'vibration': (0, 100)
    }

    for col, (min_v, max_v) in ranges.items():
        if col in df.columns:
            invalid = (df[col] < min_v) | (df[col] > max_v)
            df.loc[invalid, col] = np.nan
            df.loc[invalid, 'data_quality'] = 'estimated'

    # Forward fill (new syntax)
    df = df.ffill()

    # Remaining NaN → invalid
    df.loc[df.isna().any(axis=1), 'data_quality'] = 'invalid'

    return df


def standardize_data(df):
    """
    Standardize data and create record_id
    """
    df = df.copy()

    df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')

    # Ensure string IDs
    df['machine_id'] = df['machine_id'].astype(str)
    df['line_id'] = df['line_id'].astype(str)

    # Unique record ID
    df['record_id'] = (
        df['machine_id'] + "_" +
        df['timestamp'].astype(str)
    )

    return df


def join_sensor_quality(sensor_df, quality_df):
    """
    Join sensor data with quality data
    """
    sensor_df = sensor_df.copy()
    quality_df = quality_df.copy()

    # Force SAME types (CRITICAL)
    sensor_df['machine_id'] = sensor_df['machine_id'].astype(str)
    quality_df['machine_id'] = quality_df['machine_id'].astype(str)

    df = pd.merge(
        sensor_df,
        quality_df[['timestamp', 'machine_id', 'result']],
        on=['timestamp', 'machine_id'],
        how='left'
    )

    df['quality_status'] = df['result'].fillna('not_checked')
    df.drop(columns=['result'], inplace=True)

    return df


def calculate_hourly_summary(df):
    """
    Calculate hourly aggregates
    """
    df = df.copy()
    df['hour'] = df['timestamp'].dt.floor('h')

    summary = (
        df.groupby(['hour', 'line_id', 'machine_id'])
        .agg(
            avg_temperature=('temperature', 'mean'),
            min_temperature=('temperature', 'min'),
            max_temperature=('temperature', 'max'),
            avg_pressure=('pressure', 'mean'),
            avg_vibration=('vibration', 'mean'),
            total_checks=('quality_status', lambda x: (x != 'not_checked').sum()),
            defect_count=('quality_status', lambda x: (x == 'fail').sum())
        )
        .reset_index()
    )

    summary['defect_rate'] = (
        summary['defect_count'] / summary['total_checks']
    ).fillna(0) * 100

    return summary

