from db_connection import get_sqlalchemy_engine
from sqlalchemy import inspect
import pandas as pd

engine = get_sqlalchemy_engine()
inspector = inspect(engine)

output = []

def log(msg):
    print(msg)
    output.append(str(msg))

def check_table_types(table_name):
    log(f"\n--- Types for {table_name} ---")
    columns = inspector.get_columns(table_name)
    for c in columns:
        log(f"  - {c['name']}: {c['type']}")

check_table_types('advantauser')
check_table_types('plan_cards')

user_id = '1967'
log(f"\n--- Checking User {user_id} in plan_cards ---")
try:
    a = pd.read_sql(f"SELECT COUNT(*) as count FROM plan_cards WHERE CAST(assign_to AS TEXT) = '{user_id}'", engine)
    log(f"Count by assign_to: {a.iloc[0,0]}")
    
    b = pd.read_sql(f"SELECT COUNT(*) as count FROM plan_cards WHERE CAST(created_by AS TEXT) = '{user_id}'", engine)
    log(f"Count by created_by: {b.iloc[0,0]}")
    
    c = pd.read_sql(f"SELECT COUNT(*) as count FROM plan_cards WHERE submitted_users LIKE '%{user_id}%'", engine)
    log(f"Count by submitted_users content: {c.iloc[0,0]}")

except Exception as e:
    log(f"Error checking user: {e}")

log("\n--- Samples from plan_cards ---")
try:
    samples = pd.read_sql("SELECT id, assign_to, created_by, submitted_users, plan_type FROM plan_cards LIMIT 10", engine)
    log(samples.to_string())
except Exception as e:
    log(f"Error fetching samples: {e}")

with open("debug_log.txt", "w") as f:
    f.write("\n".join(output))
