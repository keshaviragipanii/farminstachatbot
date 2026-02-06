from db_connection import get_sqlalchemy_engine
from sqlalchemy import inspect

engine = get_sqlalchemy_engine()
inspector = inspect(engine)

with open("schema_dump.txt", "w") as f:
    for table in ['advantauser', 'plan_cards', 'designations', 'user_location', 'roles']:
        f.write(f"Table: {table}\n")
        columns = inspector.get_columns(table)
        f.write(f"Columns: {','.join([c['name'] for c in columns])}\n")
        f.write("-" * 20 + "\n")
