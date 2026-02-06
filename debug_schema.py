import pandas as pd
from db_connection import get_db_connection

def inspect_schema():
    conn = get_db_connection()
    if not conn:
        print("Failed to connect.")
        return

    try:
        # Check columns for 'activity' table
        query = """
        SELECT column_name, data_type 
        FROM information_schema.columns 
        WHERE table_name = 'activity';
        """
        df = pd.read_sql(query, conn)
        print("--- Table: activity ---")
        print(df)
        
        # Check a sample row
        print("\n--- Sample Row ---")
        df_sample = pd.read_sql("SELECT * FROM activity LIMIT 1", conn)
        print(df_sample.head())

    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    inspect_schema()
