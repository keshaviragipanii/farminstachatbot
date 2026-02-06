import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

def get_available_models():
    """
    Returns a list containing ONLY Gemini 3 Flash as requested.
    """
    return ["models/gemini-3-flash-preview"]
