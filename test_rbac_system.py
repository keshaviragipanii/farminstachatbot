import os
import pandas as pd
from dotenv import load_dotenv
from rbac_core import get_user_details, get_allowed_scope
from chat_engine import get_rbac_response
from db_connection import get_db_connection

# Load env vars
load_dotenv()

def test_system():
    print("=== STARTING SYSTEM VERIFICATION ===\n")
    
    # 1. Test Connectivity
    print("[1] Testing DB Connection...")
    conn = get_db_connection()
    if not conn:
        print("❌ DB Connection Failed!")
        return
    else:
        print("✅ DB Connection OK!")
        conn.close()

    # 2. Pick a test user (Field Officer)
    # We need to find a user who is likely a Field Officer (roleid 4)
    conn = get_db_connection()
    try:
        print("\n[2] Finding a Field Officer (Role 4)...")
        fo = pd.read_sql("SELECT id FROM users WHERE roleid = '4' LIMIT 1", conn)
        if fo.empty:
            print("⚠️ No Field Officer found (roleid=4). Skipping FO test.")
        else:
            fo_id = str(fo.iloc[0]['id'])
            print(f"   Found Field Officer ID: {fo_id}")
            
            # Test Scope
            details = get_user_details(fo_id)
            print(f"   Details: {details}")
            scope = get_allowed_scope(fo_id, details['roleid'])
            print(f"   Calculated Scope Size: {len(scope)} (Should be 1)")
            print(f"   Scope: {scope}")
            
            if len(scope) == 1 and scope[0] == fo_id:
                print("✅ Field Officer Scope Correct (Self-only)")
            else:
                print("❌ Field Officer Scope INCORRECT!")

            # Test Chat Query
            print("   Testing Chat Query for FO...")
            q = "Show my plans"
            ans = get_rbac_response(q, scope)
            print(f"   AI Response: {ans}\n")

    except Exception as e:
        print(f"❌ Error testing FO: {e}")

    # 3. Pick a test Manager
    try:
        print("\n[3] Finding a Manager (Reportees > 0)...")
        # Find someone who is a reporting_user_id for others
        query = """
            SELECT DISTINCT m.id as reporting_user_id
            FROM users m
            JOIN users s ON m.id = s.reporting_user_id
            LIMIT 1
        """
        mgr = pd.read_sql(query, conn)
        
        if mgr.empty:
            print("⚠️ No Manager with reportees found.")
        else:
            mgr_id = str(mgr.iloc[0]['reporting_user_id'])
            print(f"   Found Manager ID: {mgr_id} (Has reportees)")
            
            details = get_user_details(mgr_id)
            print(f"   Details: {details}")
            
            if details:
                scope = get_allowed_scope(mgr_id, details['roleid'])
                print(f"   Calculated Scope Size: {len(scope)} (Should be > 1)")
                print(f"   Sample Scope: {scope[:5]}...")
                
                if len(scope) > 1:
                    print("✅ Manager Scope Correct (>1)")
                else:
                    print("❌ Manager Scope INCORRECT (Should include reportees)!")

                # Test Chat Query
                print("   Testing Chat Query for Manager...")
                q = "How many plans are pending approval in my team?"
                ans = get_rbac_response(q, scope)
                print(f"   AI Response: {ans}\n")
            else:
                print("❌ Could not fetch manager details.")

    except Exception as e:
        print(f"❌ Error testing Manager: {e}")
    finally:
        if conn: conn.close()

if __name__ == "__main__":
    test_system()
