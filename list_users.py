from db_connection import get_sqlalchemy_engine
import pandas as pd

engine = get_sqlalchemy_engine()

try:
    users = pd.read_sql("SELECT id, first_name, last_name, designation, roleid FROM advantauser LIMIT 10", engine)
    print("\nFirst 10 Users in advantauser:")
    print(users)
except Exception as e:
    print(f"Error: {e}")
