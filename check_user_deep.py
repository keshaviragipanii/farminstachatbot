from db_connection import get_sqlalchemy_engine
import pandas as pd

engine = get_sqlalchemy_engine()

user_id = '1967'
print(f"--- Deep Checking User {user_id} ---")

try:
    user = pd.read_sql(f"SELECT id, first_name, roleid, designation, designation_id, reporting_user_id FROM users WHERE id = '{user_id}'", engine)
    print("\nUsers Record:")
    print(user.to_string())
    
    # Check all possible linking columns in plan_cards
    cols_to_check = ['assign_to', 'created_by', 'updated_by', 'kg_user_id', 'submitted_users']
    for col in cols_to_check:
        q = f"SELECT COUNT(*) as count FROM plan_cards WHERE CAST({col} AS TEXT) LIKE '%{user_id}%'"
        res = pd.read_sql(q, engine)
        print(f"Count in plan_cards.{col}: {res.iloc[0,0]}")

except Exception as e:
    print(f"Error: {e}")
