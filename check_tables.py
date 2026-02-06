"""Script to list all tables in the database with their schemas"""
from db_connection import get_sqlalchemy_engine
from sqlalchemy import text

engine = get_sqlalchemy_engine()

with engine.connect() as conn:
    query = text("""
        SELECT table_schema, table_name 
        FROM information_schema.tables 
        WHERE table_type = 'BASE TABLE'
        ORDER BY table_schema, table_name;
    """)
    result = conn.execute(query)
    for row in result:
        print(f"{row[0]}.{row[1]}")
