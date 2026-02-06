"""Quick script to verify row counts in all tables"""
from db_connection import get_sqlalchemy_engine
from sqlalchemy import text

engine = get_sqlalchemy_engine()
tables = ['advantaplancards', 'users', 'users_locations', 'roles', 'input_companies', 'designations']

with engine.connect() as conn:
    print("Database Table Row Counts:")
    print("-" * 40)
    for table in tables:
        result = conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
        count = result.fetchone()[0]
        print(f"  {table}: {count} rows")
    print("-" * 40)
