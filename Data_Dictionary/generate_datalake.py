import pandas as pd
import numpy as np
from faker import Faker
import os
import random
from datetime import datetime, timedelta
import re

# Initialize Faker
fake = Faker()
Faker.seed(42)
np.random.seed(42)
random.seed(42)

# Configuration
NUM_CUSTOMERS = 10000
START_DATE = datetime(2025, 1, 1)
END_DATE = datetime(2025, 12, 31)
DAYS_IN_YEAR = (END_DATE - START_DATE).days + 1
OUTPUT_DIR = 'Datalake'

# Ensure output directory exists
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

# --- Metadata Parsing ---
metadata_file = 'meta_data_simulated.csv'
metadata = pd.read_csv(metadata_file)

# --- 1. Shared Entity Pools ---

# Customers
cust_ids = [f"CUST_{i:04d}" for i in range(1, NUM_CUSTOMERS + 1)]
msisdns = [f"91{random.randint(7000000000, 9999999999)}" for _ in range(NUM_CUSTOMERS)]

# Infrastructure
tower_ids = [f"TWR_{i:03d}" for i in range(1, 500)]
hardware_ids = [f"HW_{i:03d}" for i in range(1, 500)]

# Marketing
campaign_ids = [i for i in range(1, 51)]
creative_ids = [f"CRT_{i:03d}" for i in range(1, 51)]

# Plans & Others
plan_ids = [101, 102, 103, 104, 105]
agent_ids = [f"AGT_{i:03d}" for i in range(1, 51)]
circle_ids = list(range(1, 23))
band_ids = [1, 2, 3, 4, 5]
vendor_ids = [1, 2, 3, 4, 5]
model_ids = list(range(1, 101))
oem_ids = list(range(1, 11))
region_ids = list(range(1, 23))
status_ids = [1, 2, 3, 4, 5]
segment_ids = [1, 2, 3, 4, 5]
# Global storage for relational consistency between FACT tables
global_invoice_ids = []

# Mapping pools to column patterns
ENTITY_POOLS = {
    'cust_id': lambda: random.choice(cust_ids),
    'msisdn': lambda: random.choice(msisdns),
    'tower_id': lambda: random.choice(tower_ids),
    'source_tower_id': lambda: random.choice(tower_ids),
    'target_tower_id': lambda: random.choice(tower_ids),
    'hardware_id': lambda: random.choice(hardware_ids),
    'campaign_id': lambda: random.choice(campaign_ids),
    'creative_asset_id': lambda: random.choice(creative_ids),
    'creative_id': lambda: random.choice(creative_ids),
    'plan_id': lambda: random.choice(plan_ids),
    'current_plan_id': lambda: random.choice(plan_ids),
    'agent_id': lambda: random.choice(agent_ids),
    'ack_agent_id': lambda: random.choice(agent_ids),
    'circle_id': lambda: random.choice(circle_ids),
    'band_id': lambda: random.choice(band_ids),
    'vendor_id': lambda: random.choice(vendor_ids),
    'model_id': lambda: random.choice(model_ids),
    'current_handset_model_id': lambda: random.choice(model_ids),
    'oem_id': lambda: random.choice(oem_ids),
    'region_id': lambda: random.choice(region_ids),
    'status_id': lambda: random.choice(status_ids),
    'segment_id': lambda: random.choice(segment_ids),
    'target_segment_id': lambda: random.choice(segment_ids),
    'imei_id': lambda: f"{random.randint(10**14, 10**15 - 1)}",
    'imsi': lambda: f"40445{random.randint(10**9, 10**10 - 1)}",
    'iccid': lambda: f"899145{random.randint(10**12, 10**13 - 1)}",
    'ip_address': lambda: fake.ipv4(),
    # Fallback for generic IDs that should be consolidated
    'inv_id': lambda: random.choice(global_invoice_ids) if global_invoice_ids else f"INV_{random.randint(100000, 999999)}"
}

def generate_value(col_name, data_type, table_name):
    col_lower = col_name.lower()
    
    # Priority 1: Specific Entity Pools
    if col_lower in ENTITY_POOLS:
        return ENTITY_POOLS[col_lower]()
    
    # Support for variants like caller_msisdn, parent_cust_id, etc.
    if 'msisdn' in col_lower: return random.choice(msisdns)
    if 'cust_id' in col_lower: return random.choice(cust_ids)
    if 'tower_id' in col_lower: return random.choice(tower_ids)
    if 'campaign_id' in col_lower: return random.choice(campaign_ids)
    if 'agent_id' in col_lower: return random.choice(agent_ids)
    
    # Priority 2: Pattern Matching
    if 'first_name' in col_lower: return fake.first_name()
    if 'last_name' in col_lower: return fake.last_name()
    if 'email' in col_lower: return fake.email()
    if 'address' in col_lower: return fake.address().replace('\n', ', ')
    if 'gender' in col_lower: return random.choice(['Male', 'Female', 'Other'])
    if 'dob' in col_lower or 'birth' in col_lower: return fake.date_of_birth(minimum_age=18, maximum_age=80).strftime('%Y-%m-%d')
    if 'lat_coord' in col_lower: return round(random.uniform(12.0, 30.0), 8)
    if 'long_coord' in col_lower: return round(random.uniform(72.0, 88.0), 8)
    if 'currency' in col_lower: return 'INR'
    if 'system_code' in col_lower: return random.choice(['SAP_ECC', 'CRM_POSTGRES', 'OSS_NETWORK', 'BILLING_V3'])
    
    # Priority 3: Data Type Defaults
    dt_clean = data_type.upper()
    
    if 'TIMESTAMP' in dt_clean or 'DATETIME' in dt_clean:
        # Random time in 2025
        secs = random.randint(0, 365 * 24 * 3600)
        return (START_DATE + timedelta(seconds=secs)).strftime('%Y-%m-%d %H:%M:%S')
    
    if 'DATE' in dt_clean:
        days = random.randint(0, 365)
        return (START_DATE + timedelta(days=days)).strftime('%Y-%m-%d')
    
    if 'BOOLEAN' in dt_clean:
        return random.choice([True, False])
    
    if 'DECIMAL' in dt_clean or 'DOUBLE' in dt_clean or 'FLOAT' in dt_clean:
        if 'pct' in col_lower or 'rate' in col_lower or 'score' in col_lower:
            return round(random.uniform(0, 100), 2)
        if 'amt' in col_lower or 'amount' in col_lower or 'cost' in col_lower or 'price' in col_lower or 'rev' in col_lower:
            return round(random.uniform(10, 5000), 2)
        return round(random.uniform(0, 1000), 2)
    
    if 'INT' in dt_clean:
        if 'id' in col_lower: return random.randint(100, 999)
        if 'count' in col_lower: return random.randint(0, 1000)
        if 'rank' in col_lower or 'order' in col_lower: return random.randint(1, 10)
        return random.randint(0, 100)
    
    # Default: UUID or Word
    if 'id' in col_lower: return str(fake.uuid4())[:8].upper()
    return fake.word().capitalize()

# --- Main Generation Loop ---

# Order tables to handle dependencies: Generate Invoices before Payments
all_tables = list(metadata['Table_Name'].unique())
# Bring FACT_INVOICE early if present
if 'FACT_INVOICE' in all_tables:
    all_tables.remove('FACT_INVOICE')
    all_tables.insert(0, 'FACT_INVOICE')

for table_name in all_tables:
    cols = metadata[metadata['Table_Name'] == table_name]
    is_fact = table_name.startswith('FACT_')
    
    # Determine row count
    if table_name in ['DIM_CUSTOMER', 'DIM_SUBSCRIBER', 'FACT_CUSTOMER_360']:
        num_rows = NUM_CUSTOMERS
    elif table_name == 'DIM_CELL_TOWER':
        num_rows = len(tower_ids)
    elif table_name == 'DIM_CAMPAIGN':
        num_rows = len(campaign_ids)
    elif is_fact:
        num_rows = 50000
    else:
        num_rows = 200
        
    print(f"Generating {table_name} ({num_rows} rows)...")
    
    data = []
    for i in range(num_rows):
        row = {}
        for _, col in cols.iterrows():
            c_name = col['Column_Name']
            c_type = col['Data_Type']
            
            # Entity Synchronization Logic
            if table_name == 'DIM_CUSTOMER' and c_name == 'cust_id':
                val = cust_ids[i]
            elif table_name == 'DIM_SUBSCRIBER' and c_name == 'msisdn':
                val = msisdns[i]
            elif table_name == 'DIM_SUBSCRIBER' and c_name == 'cust_id':
                val = cust_ids[i]
            elif table_name == 'DIM_CELL_TOWER' and c_name == 'tower_id':
                val = tower_ids[i]
            elif table_name == 'DIM_CAMPAIGN' and c_name == 'campaign_id':
                val = campaign_ids[i]
            elif table_name == 'FACT_CUSTOMER_360' and c_name == 'cust_id':
                val = cust_ids[i]
            elif table_name == 'FACT_CUSTOMER_360' and c_name == 'msisdn':
                val = msisdns[i]
            elif table_name == 'FACT_INVOICE' and c_name == 'inv_id':
                val = f"INV_{random.randint(100000, 999999)}"
                global_invoice_ids.append(val)
            else:
                val = generate_value(c_name, c_type, table_name)
            
            row[c_name] = val
        data.append(row)
    
    df = pd.DataFrame(data)
    df.to_csv(os.path.join(OUTPUT_DIR, f"{table_name}.csv"), index=False)

print(f"\nAll {len(all_tables)} tables generated successfully in '{OUTPUT_DIR}' directory.")
