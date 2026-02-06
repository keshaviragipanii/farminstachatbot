import pandas as pd
from db_connection import get_db_connection

def get_user_details(user_id):
    """
    Fetches basic user details: Name, Role ID, Designation ID from advantauser.
    """
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        user_id = str(user_id) # Ensure string type
        # Updated to use users table
        query = "SELECT id, first_name, last_name, roleid, designation FROM users WHERE id = %s"
        df = pd.read_sql(query, conn, params=(user_id,))
        conn.close()
        
        if df.empty:
            return None
        return df.iloc[0].to_dict()
    except Exception as e:
        print(f"Error fetching user: {e}")
        if conn: conn.close()
        return None

def get_allowed_scope(user_id, role_id):
    """
    Returns a list of User IDs that the given user is allowed to access.
    - If Manager (Role 1, 2, 3, 5): Returns Self + All Direct/Indirect Reportees.
    - If Field Force (Role 4): Returns Self only.
    """
    # Manager Roles: 1 (Admin), 2 (Admin), 3 (Manager), 5 (Manager/FF). 
    MANAGER_ROLES = [1, 2, 3, 5, '1', '2', '3', '5'] 
    
    # Convert to string for DB query compatibility (since id is text)
    user_id_str = str(user_id)
    
    # Ensure role_id comparison handles potentially string/int differences
    is_manager = str(role_id) in [str(r) for r in MANAGER_ROLES]
 
    if not is_manager:
        # Strict restriction for field force
        return [user_id_str]
    
    conn = get_db_connection()
    if not conn:
        return [user_id_str]
    
    try:
        # Recursive CTE to get the hierarchy using users
        query = """
        WITH RECURSIVE subordinate_tree AS (
            -- Base case: The manager themselves
            SELECT id
            FROM users
            WHERE id = %s
            
            UNION ALL
            
            -- Recursive step: People reporting to anyone in the tree
            SELECT u.id
            FROM users u
            INNER JOIN subordinate_tree st ON u.reporting_user_id = st.id
        )
        SELECT id FROM subordinate_tree;
        """
        
        df = pd.read_sql(query, conn, params=(user_id_str,))
        conn.close()
        
        if df.empty:
            return [user_id_str]
        
        # Convert to list of strings
        return df['id'].astype(str).tolist()
        
    except Exception as e:
        print(f"Error calculating scope: {e}")
        if conn: conn.close()
        # Fail safe: Return only self if something breaks
        return [user_id_str]

if __name__ == "__main__":
    # Test
    print("Testing RBAC Logic...")
    
    # Needs a real ID from the DB to test effectively
    # Placeholder for logic verification
    pass
