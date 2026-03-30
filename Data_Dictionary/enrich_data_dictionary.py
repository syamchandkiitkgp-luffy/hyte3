import pandas as pd
import sys
import os
import time
try:
    from tqdm import tqdm
except ImportError:
    def tqdm(iterable, *args, **kwargs):
        print("tqdm not found, progress bar disabled")
        return iterable

try:
    from gemini_client import get_client
except ImportError:
    print("Error: Could not import GeminiClient. Please ensure gemini_client.py and config.py are in the current directory.")
    sys.exit(1)

INPUT_FILE = 'data_dictionary_base.csv'
OUTPUT_FILE = 'data_dictionary_enriched_v2.csv'

def generate_table_description(client, table_name, df_table):
    columns = df_table['Column Name'].tolist()
    # Get a consolidated sample of unique values across columns to give context
    # taking top 3 values from first 5 columns to keep prompt short but useful
    samples = {}
    for _, row in df_table.head(5).iterrows():
        try:
            val_list = eval(row['Unique Values']) if isinstance(row['Unique Values'], str) else row['Unique Values']
            if isinstance(val_list, list):
                samples[row['Column Name']] = val_list[:3]
        except:
            pass
            
    prompt = f"""
    You are a data engineer documenting a telecom datasets.
    Provide a concise description of what the following table represents in less than 150 words.
    The description should account for RAG system needs to identify this table for relevant analysis.

    Table Name: {table_name}
    Column Names: {', '.join(columns)}
    Sample Data Context: {samples}
    
    The output should contain the below sections:
    Purpose: Purpose of the dataset, what it contains and why it is created from the context of telecom industry.
    Insights Scope: What insights can be derived from this dataset. 
    Lowest Granularity: What is the lowest level of granularity of data is available in the dataset 
    """
    
    # User requested: Thinking budget < 1000 tokens (mapped to maxOutputTokens) and temperature 0.8
    gen_config = {
        "temperature": 0.8,
        "maxOutputTokens": 1000, 
    }
    return client.call(prompt, generation_config=gen_config)

def generate_column_description(client, row, table_description):
    try:
        val_list = eval(row['Unique Values']) if isinstance(row['Unique Values'], str) else row['Unique Values']
        sample_vals = val_list[:10] if isinstance(val_list, list) else str(val_list)[:100]
    except:
        sample_vals = "N/A"

    prompt = f"""
    You are a data engineer building a data dictionary for a RAG system.
    Provide a concise column description (less than 50 words). 
    Table: {row['Table Name']}
    Table Context: {table_description}
    Column: {row['Column Name']}
    Fill Rate: {row['Fill Rate']}
    Sample Values: {sample_vals}
    
    The output should contain the below information:
    1. Definition of the column in the context of dataset and telecom industry
    2. Role of the column as key/joins etc.
    3. KPI Potential of the column
    4. Industry significance of the column 
    
    Column Description:
    """
    
    gen_config = {
        "temperature": 0.8,
        "maxOutputTokens": 1000,
    }
    return client.call(prompt, generation_config=gen_config)

def main():
    if not os.path.exists(INPUT_FILE):
        print(f"Error: {INPUT_FILE} not found.")
        return

    print(f"Reading {INPUT_FILE}...")
    df = pd.read_csv(INPUT_FILE)
    
    # Initialize new columns if they don't exist
    if 'Table Description' not in df.columns:
        df['Table Description'] = ''
    if 'Column Description' not in df.columns:
        df['Column Description'] = ''

    client = get_client()
    
    # 1. Generate Table Descriptions
    unique_tables = df['Table Name'].unique()
    print(f"Generating descriptions for {len(unique_tables)} tables...")
    
    table_descriptions = {}
    
    for table in tqdm(unique_tables, desc="Table Descriptions"):
        # Check if we already have a description (in case of restart)
        existing_desc = df[df['Table Name'] == table]['Table Description'].iloc[0]
        if existing_desc and str(existing_desc) != 'nan':
            table_descriptions[table] = existing_desc
            continue
            
        df_table = df[df['Table Name'] == table]
        desc = generate_table_description(client, table, df_table)
        table_descriptions[table] = desc
        
        # Update dataframe immediately
        df.loc[df['Table Name'] == table, 'Table Description'] = desc
        
        # Save intermediate progress occasionally
        # df.to_csv(OUTPUT_FILE, index=False)

    print("\nGenerating column descriptions...")
    
    # 2. Generate Column Descriptions
    # Iterate through rows
    for index, row in tqdm(df.iterrows(), total=df.shape[0], desc="Column Descriptions"):
        if row['Column Description'] and str(row['Column Description']) != 'nan':
            continue
            
        table_desc = table_descriptions.get(row['Table Name'], "")
        col_desc = generate_column_description(client, row, table_desc)
        
        df.at[index, 'Column Description'] = col_desc
        
        # Periodic save every 50 rows
        if index % 50 == 0:
            df.to_csv(OUTPUT_FILE, index=False)

    # Final Save
    df.to_csv(OUTPUT_FILE, index=False)
    print(f"\nSuccessfully generated {OUTPUT_FILE} with descriptions.")

if __name__ == "__main__":
    main()
