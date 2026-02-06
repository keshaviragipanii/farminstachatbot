from db_connection import get_sqlalchemy_engine
from sqlalchemy import text

engine = get_sqlalchemy_engine()

with engine.connect() as conn:
    res = conn.execute(text("SELECT DISTINCT kg_user_id FROM plan_cards WHERE assign_to = '46813'")).fetchall()
    print(f"kg_user_id for assign_to 46813: {res}")
    
    # Also check if 1967 appears in kg_user_id anywhere
    res = conn.execute(text("SELECT COUNT(*) FROM plan_cards WHERE kg_user_id = '1967'")).scalar()
    print(f"Count of records where kg_user_id is 1967: {res}")
