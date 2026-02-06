"""
Seed the advantaplancards table with data from the new plancards.csv file.
"""

import os
import pandas as pd
import numpy as np
from db_connection import get_db_connection, get_sqlalchemy_engine
from sqlalchemy import text

TABLE_NAME = 'advantaplancards'

def seed_plancards():
    """Seed the advantaplancards table with data from plancards.csv"""
    
    csv_path = os.path.join(os.path.dirname(__file__), 'plancards.csv')
    
    if not os.path.exists(csv_path):
        print(f"❌ CSV file not found: {csv_path}")
        return False
    
    print(f"📂 Loading CSV from: {csv_path}")
    
    try:
        df = pd.read_csv(csv_path, low_memory=False)
        print(f"✅ Loaded {len(df)} rows from CSV")
    except Exception as e:
        print(f"❌ Error loading CSV: {e}")
        return False
    
    print(f"📊 Columns: {list(df.columns)}")
    
    # Clean up the data
    df = df.replace('NULL', None)
    df = df.replace('', None)
    
    # Replace NaN with None for proper SQL NULL handling
    df = df.where(pd.notnull(df), None)
    
    # Remove duplicate rows
    original_len = len(df)
    df = df.drop_duplicates()
    if len(df) < original_len:
        print(f"📝 Removed {original_len - len(df)} duplicate rows")
    
    print(f"📊 Final row count: {len(df)}")
    
    # Get database connection
    conn = get_db_connection()
    if not conn:
        print("❌ Could not connect to database")
        return False
    
    try:
        cursor = conn.cursor()
        
        # Check if table exists
        cursor.execute(f"""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = '{TABLE_NAME}'
            );
        """)
        table_exists = cursor.fetchone()[0]
        
        if not table_exists:
            print(f"❌ Table '{TABLE_NAME}' does not exist!")
            return False
        
        cursor.execute(f"SELECT COUNT(*) FROM {TABLE_NAME};")
        existing_count = cursor.fetchone()[0]
        print(f"📊 Existing rows in {TABLE_NAME}: {existing_count}")
        
        # Use DELETE instead of TRUNCATE (doesn't require owner permissions)
        print(f"🗑️  Deleting all rows from {TABLE_NAME} table...")
        cursor.execute(f"DELETE FROM {TABLE_NAME};")
        conn.commit()
        print("✅ Table cleared successfully")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error during table preparation: {e}")
        import traceback
        traceback.print_exc()
        conn.rollback()
        conn.close()
        return False
    
    # Insert data using SQLAlchemy
    try:
        engine = get_sqlalchemy_engine()
        
        print(f"📤 Inserting {len(df)} rows into {TABLE_NAME}...")
        
        # Insert all data at once
        df.to_sql(TABLE_NAME, engine, if_exists='append', index=False)
        
        print(f"✅ Successfully inserted {len(df)} rows into {TABLE_NAME}")
        
        # Verify insertion
        with engine.connect() as conn:
            result = conn.execute(text(f"SELECT COUNT(*) FROM {TABLE_NAME};"))
            final_count = result.fetchone()[0]
            print(f"📊 Verification: {TABLE_NAME} now has {final_count} rows")
        
        return True
        
    except Exception as e:
        print(f"❌ Error inserting data: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("  Seeding advantaplancards table with correct plancards.csv")
    print("=" * 60)
    
    success = seed_plancards()
    
    if success:
        print("\n🎉 Database seeding completed successfully!")
    else:
        print("\n💥 Database seeding failed!")
