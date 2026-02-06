from chat_engine import get_rbac_response
import os

def test_queries():
    # User ID 40977 was in the screenshot
    scope = ['40977']
    
    queries = [
        "when was the last time i met Surendra Kumar",
        "which farmer do i interact with the most",
        "What should be my next step for Surendra Kumar considering our last meeting?"
    ]
    
    print("starting Test Queries...")
    print("="*50)
    
    for q in queries:
        print(f"QUESTION: {q}")
        response = get_rbac_response(q, scope)
        print(f"RESPONSE: {response}")
        print("-" * 50)

if __name__ == "__main__":
    test_queries()
