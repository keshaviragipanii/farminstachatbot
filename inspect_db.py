from db_connection import get_sqlalchemy_engine
from sqlalchemy import inspect

engine = get_sqlalchemy_engine()
inspector = inspect(engine)

for table in inspector.get_table_names():
    print(f"Table: {table}")
    columns = inspector.get_columns(table)
    for column in columns:
        print(f"  - {column['name']} ({column['type']})")
    print("-" * 20)
