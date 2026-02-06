from db_connection import get_sqlalchemy_engine
from sqlalchemy import text

engine = get_sqlalchemy_engine()

user_id = '46813'
print(f"--- Scalar Checking User {user_id} ---")

with engine.connect() as conn:
    res = conn.execute(text(f"SELECT roleid, designation, reporting_user_id FROM users WHERE id = '{user_id}'")).fetchone()
    if res:
        print(f"Role ID: {res[0]}")
        print(f"Designation: {res[1]}")
        print(f"Reporting User ID: {res[2]}")
    else:
        print("User not found")

    # Check if a user is a MANAGER for anyone
    res = conn.execute(text(f"SELECT COUNT(*) FROM users WHERE reporting_user_id = '{user_id}'")).scalar()
    print(f"Count of direct reportees for {user_id}: {res}")
