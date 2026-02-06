from farmer_intelligence import FarmerIntelligence
from db_connection import get_sqlalchemy_engine
from sqlalchemy import text
import pandas as pd

def verify():
    engine = get_sqlalchemy_engine()
    with engine.connect() as conn:
        # Get a sample phone number
        result = conn.execute(text("SELECT crm_phone_number FROM advantaplancards WHERE crm_phone_number IS NOT NULL LIMIT 1"))
        row = result.fetchone()
        if not row:
            print("❌ No farmers found in database.")
            return
        
        phone = row[0]
        print(f"🔍 Verifying Intelligence for Farmer with Phone: {phone}")
        print("-" * 40)
        
        fi = FarmerIntelligence(phone)
        
        print(f"📖 Narrative: {fi.get_narrative()}")
        print("-" * 40)
        
        depth, recency, summary = fi.get_relationship_depth()
        print(f"🏺 Depth: {depth}, Recency: {recency}")
        print(f"📝 Summary: {summary}")
        print("-" * 40)
        
        status, desc = fi.get_interaction_rhythm()
        print(f"💓 Rhythm Status: {status}")
        print(f"📜 Description: {desc}")
        print("-" * 40)
        
        anchors = fi.get_basic_anchors()
        print(f"⚓ Anchors: {anchors}")
        print("-" * 40)
        
        history = fi.get_crop_product_history()
        print(f"🌾 Crop/Product Journey ({len(history)} items):")
        for item in history:
            print(f"  - {item}")
        print("-" * 40)
        
        nudges = fi.get_nudges()
        print("💡 Nudges:")
        for n in nudges:
            print(f"  - {n}")

if __name__ == "__main__":
    verify()
