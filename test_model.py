import os
from dotenv import load_dotenv
from chat_engine import get_rbac_response
from utils import get_available_models

load_dotenv()

def test_gemini_3():
    print("Testing Model Availability...")
    models = get_available_models()
    print(f"Available models: {models}")
    assert models == ["models/gemini-3-flash-preview"], f"Expected ONLY gemini-3-flash-preview, got {models}"
    
    print("\nTesting Chat Engine with Gemini 3 Flash...")
    # Test with a simple query and a dummy allowed_id
    question = "Say hello and identify yourself."
    allowed_ids = ['1368'] 
    
    try:
        response = get_rbac_response(question, allowed_ids)
        print("-" * 20)
        print(f"FINAL RESPONSE: {response}")
        print("-" * 20)
    except Exception as e:
        print(f"Error during test: {e}")

if __name__ == "__main__":
    test_gemini_3()
