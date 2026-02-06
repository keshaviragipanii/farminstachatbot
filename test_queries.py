from chat_engine import get_rbac_response
import os
from dotenv import load_dotenv

load_dotenv()

def test_queries():
    # Test with user ID 46813 who has plans
    user_id = '46813'
    allowed_ids = [user_id]
    
    queries = [
        "What is my designation name and my role name?",
        "Show me my plancards",
        "Show me my plan_type and card_type from plan_cards.",
        "List all my submitted_users for 'adhoc' plans.",
        "What are my assigned location IDs?",
        "Who is my manager and what is their first name?"
    ]
    
    print(f"Testing queries for user ID: {user_id}\n")
    
    for q in queries:
        print(f"Question: {q}")
        try:
            response = get_rbac_response(q, allowed_ids)
            print(f"Response: {response}")
        except Exception as e:
            print(f"Error: {e}")
        print("-" * 30)

if __name__ == "__main__":
    test_queries()
