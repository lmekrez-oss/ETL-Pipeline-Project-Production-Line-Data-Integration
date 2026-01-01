import pandas as pd
import os


def extract_sensor_data(file_path):
    """
    Extract production sensor data
    """
    if not os.path.exists(file_path):
        print(f"❌ Fichier introuvable : {file_path}")
        return pd.DataFrame()

    df = pd.read_csv(file_path)

    # Normalize column names
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("(", "")
        .str.replace(")", "")
        .str.replace("/", "_")
    )

    # Timestamp
    if 'timestamp' not in df.columns:
        print("❌ Colonne timestamp introuvable dans les données capteurs")
        return pd.DataFrame()

    df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')

    # Simulate identifiers
    if 'machine_id' not in df.columns:
        df['machine_id'] = 'machine_1'

    if 'line_id' not in df.columns:
        df['line_id'] = 'line_1'

    print("✅ Données capteurs extraites avec succès")
    return df


def extract_quality_data(file_path):
    """
    Extract quality / fault detection data
    """
    if not os.path.exists(file_path):
        print(f"❌ Fichier introuvable : {file_path}")
        return pd.DataFrame()

    df = pd.read_csv(file_path)

    # Normalize column names
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("(", "")
        .str.replace(")", "")
        .str.replace("/", "_")
    )

    # Timestamp
    if 'timestamp' not in df.columns:
        print("❌ Colonne timestamp introuvable dans les données qualité")
        return pd.DataFrame()

    df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')

    # Fault label -> result
    if 'fault_label' in df.columns:
        df['result'] = df['fault_label'].apply(
            lambda x: 'fail' if x == 1 else 'pass'
        )
    else:
        df['result'] = 'unknown'

    # Simulate identifiers
    df['machine_id'] = 'machine_1'
    df['line_id'] = 'line_1'

    print("✅ Données qualité extraites avec succès")
    return df

