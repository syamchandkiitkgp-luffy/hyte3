import os
import pandas as pd
import json
import numpy as np

DATALAKE_DIR = 'Datalake'
OUTPUT_FILE = 'data_dictionary_base.csv'

def get_unique_values(series, limit=50):
    unique_vals = series.dropna().unique()
    if len(unique_vals) > limit:
        # Randomly sample if more than limit
        return np.random.choice(unique_vals, limit, replace=False).tolist()
    return unique_vals.tolist()

def convert_to_serializable(obj):
    if isinstance(obj, (np.integer, np.int64)):
        return int(obj)
    elif isinstance(obj, (np.floating, np.float64)):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, (pd.Timestamp, pd.Timedelta)):
        return str(obj)
    return obj

def generate_dictionary_base():
    dictionary_data = []

    if not os.path.exists(DATALAKE_DIR):
        print(f"Error: Directory '{DATALAKE_DIR}' not found.")
        return

    files = [f for f in os.listdir(DATALAKE_DIR) if f.endswith('.csv')]
    
    print(f"Found {len(files)} CSV files. Processing...")

    for file in files:
        table_name = os.path.splitext(file)[0]
        file_path = os.path.join(DATALAKE_DIR, file)
        
        try:
            df = pd.read_csv(file_path)
            row_count = len(df)
            
            for col in df.columns:
                fill_rate = 0.0
                if row_count > 0:
                    fill_rate = round(df[col].count() / row_count, 4)
                
                unique_vals = get_unique_values(df[col])
                # Clean unique values for JSON serialization
                unique_vals = [convert_to_serializable(x) for x in unique_vals]

                dictionary_data.append({
                    "Table Name": table_name,
                    "Column Name": col,
                    "Fill Rate": fill_rate,
                    "Unique Values": unique_vals
                })
        except Exception as e:
            print(f"Error processing {file}: {e}")

    df_out = pd.DataFrame(dictionary_data)
    df_out.to_csv('data_dictionary_base.csv', index=False)
    
    print(f"Successfully generated 'data_dictionary_base.csv' with {len(dictionary_data)} entries.")

if __name__ == "__main__":
    generate_dictionary_base()
