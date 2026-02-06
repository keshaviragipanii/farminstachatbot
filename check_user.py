from db_connection import get_sqlalchemy_engine
import pandas as pd

engine = get_sqlalchemy_engine()

user_id = '1967'
print(f"--- Checking User {user_id} ---")

try:
    user = pd.read_sql(f"SELECT id, first_name, designation, designation_id FROM users WHERE id = '{user_id}'", engine)
    print("\nUsers Record:")
    print(user)
    
    plans = pd.read_sql(f"SELECT COUNT(*) as plan_count FROM advantaplancards WHERE assign_to = '{user_id}'", engine)
    print("\nPlan Cards Count:")
    print(plans)
    
    locations = pd.read_sql(f"SELECT COUNT(*) as location_count FROM users_locations WHERE user_id = '{user_id}'", engine)
    print("\nUser Location Count:")
    print(locations)

except Exception as e:
    print(f"Error: {e}")
