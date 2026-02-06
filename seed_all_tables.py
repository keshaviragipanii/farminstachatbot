"""
Seed multiple database tables with corrected CSV data.
Tables to seed: plancards, users, userlocations, roles, input_companies, designations
"""

import os
import pandas as pd
from db_connection import get_db_connection, get_sqlalchemy_engine
from sqlalchemy import text

# CSV file to table mapping
TABLE_MAPPINGS = {
    'plancards.csv': 'advantaplancards',
    'users.csv': 'users',
    'userlocations.csv': 'users_locations',
    'roles.csv': 'roles',
    'input_company.csv': 'input_companies',
    'designation.csv': 'designations',
    'activity.csv': 'public.activity'
}



def seed_table(csv_file, table_name, engine):
    """Seed a single table from a CSV file"""
    
    csv_path = os.path.join(os.path.dirname(__file__), csv_file)
    
    if not os.path.exists(csv_path):
        print(f"  ⚠️  CSV file not found: {csv_file} - skipping")
        return False
    
    print(f"\n📂 Processing {csv_file} -> {table_name}")
    
    try:
        df = pd.read_csv(csv_path, low_memory=False)
        print(f"  ✅ Loaded {len(df)} rows")
    except Exception as e:
        print(f"  ❌ Error loading CSV: {e}")
        return False
    
    # Clean up the data
    df = df.replace('NULL', None)
    df = df.replace('', None)
    df = df.where(pd.notnull(df), None)
    
    # Remove duplicates
    original_len = len(df)
    df = df.drop_duplicates()
    if len(df) < original_len:
        print(f"  📝 Removed {original_len - len(df)} duplicates, {len(df)} unique rows")
    
    # Delete existing data or prepare for replacement
    if_exists_behavior = 'append'
    if table_name == 'public.activity':
        if_exists_behavior = 'replace'
        print(f"  🔄 Will REPLACE {table_name}")
    else:
        try:
            with engine.connect() as conn:
                result = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
                existing = result.fetchone()[0]
                print(f"  📊 Existing rows: {existing}")
                
                conn.execute(text(f"DELETE FROM {table_name}"))
                conn.commit()
                print(f"  🗑️  Cleared existing data")
        except Exception as e:
            print(f"  ⚠️  Could not clear table {table_name} (might not exist): {e}")
            if_exists_behavior = 'replace'
    
    # Insert new data
    try:
        df.to_sql(table_name.replace('public.', ''), engine, if_exists=if_exists_behavior, index=False)
        print(f"  ✅ Inserted/Replaced {len(df)} rows")

        
        # Verify
        with engine.connect() as conn:
            result = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
            count = result.fetchone()[0]
            print(f"  📊 Verification: {table_name} now has {count} rows")
        
        return True
    except Exception as e:
        print(f"  ❌ Error inserting data: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("=" * 60)
    print("  Seeding All Database Tables with Corrected CSV Data")
    print("=" * 60)
    
    engine = get_sqlalchemy_engine()
    
    # Seed each table
    success_count = 0
    failed_tables = []
    
    for csv_file, table_name in TABLE_MAPPINGS.items():
        if seed_table(csv_file, table_name, engine):
            success_count += 1
        else:
            failed_tables.append(table_name)
    
    print("\n" + "=" * 60)
    print(f"  ✅ Completed: {success_count}/{len(TABLE_MAPPINGS)} tables seeded")
    if failed_tables:
        print(f"  ❌ Failed: {', '.join(failed_tables)}")
    print("=" * 60)

if __name__ == "__main__":
    main()
