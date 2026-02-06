from db_connection import get_sqlalchemy_engine
from sqlalchemy import text

engine = get_sqlalchemy_engine()

with engine.connect() as conn:
    # Query to get all tables in all schemas except system schemas
    query = text("""
        SELECT table_schema, table_name 
        FROM information_schema.tables 
        WHERE table_schema NOT IN ('information_schema', 'pg_catalog')
        ORDER BY table_schema, table_name;
    """)
    result = conn.execute(query)
    tables = [f"{row[0]}.{row[1]}" for row in result]
    for t in tables:
        print(t)
