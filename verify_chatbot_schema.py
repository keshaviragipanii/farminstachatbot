"""
Verification script for chatbot schema connections.
Tests if the chatbot can correctly perform JOINs and query different tables.
"""

from chat_engine import get_rbac_response
import os

def test_queries():
    # Test cases with expected data sources
    test_cases = [
        {
            "name": "User Profile (users table)",
            "question": "What is my email and phone number?",
            "scope": ['1368']
        },
        {
            "name": "Plan Cards (advantaplancards table)",
            "question": "How many plans are assigned to me?",
            "scope": ['1368']
        },
        {
            "name": "Designation Join (users + designations)",
            "question": "What is my designation name?",
            "scope": ['1368']
        },
        {
            "name": "Location Join (users + users_locations)",
            "question": "Where are my assigned locations?",
            "scope": ['1368']
        }
    ]
    
    print("=" * 60)
    print("  Verifying Chatbot Schema Connections")
    print("=" * 60)
    
    for case in test_cases:
        print(f"\n🔍 Testing: {case['name']}")
        print(f"❓ Question: {case['question']}")
        print(f"🆔 Scope: {case['scope']}")
        
        try:
            response = get_rbac_response(case['question'], case['scope'])
            print(f"🤖 Chatbot Response: {response}")
        except Exception as e:
            print(f"❌ Error: {e}")
            
    print("\n" + "=" * 60)
    print("  Verification Complete")
    print("=" * 60)

if __name__ == "__main__":
    test_queries()
