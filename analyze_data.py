from db_connection import get_sqlalchemy_engine
from sqlalchemy import text
import pandas as pd

engine = get_sqlalchemy_engine()

def analyze():
    with engine.connect() as conn:
        print("--- Unique Activities ---")
        result = conn.execute(text("SELECT DISTINCT activity FROM advantaplancards"))
        activities = [row[0] for row in result]
        for a in activities:
            print(f"- {a}")

        print("\n--- Farmer Sample ---")
        query = text("""
            SELECT crm_customer_name, crm_phone_number, village_name, land_type, created_date, activity, crop_name, product_name
            FROM advantaplancards
            LIMIT 10
        """)
        df = pd.read_sql(query, conn)
        print(df.to_string())

if __name__ == "__main__":
    analyze()
