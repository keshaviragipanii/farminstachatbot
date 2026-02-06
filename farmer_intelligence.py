import pandas as pd
from datetime import datetime, timedelta
from db_connection import get_sqlalchemy_engine
from sqlalchemy import text

# Activity Category Mappings based on keywords or IDs
# This is a simplified mapping for demonstration
ACTIVITY_CATEGORIES = {
    'group': ['Group Meeting', 'Mass Campaign', 'Field Day', 'Field Trip', 'Mega VLM', 'PSA', 'VLM', 'Village Stop'],
    'individual': ['Individual Visit', 'Farmer Connect', 'Farmer Profile', 'Lot Record', 'One to One', 'Door to Door', 'Individual Farmer Visit'],
    'demo': ['Demo', 'Demonstration', 'Technology Demonstration', 'Demo Plot', 'LST', 'Singlecut Demo', 'Multicut Demo']
}

def get_activity_category(activity_name):
    activity_name_lower = activity_name.lower()
    for category, keywords in ACTIVITY_CATEGORIES.items():
        for keyword in keywords:
            if keyword.lower() in activity_name_lower:
                return category
    return 'other'

class FarmerIntelligence:
    def __init__(self, farmer_phone):
        self.farmer_phone = farmer_phone
        self.engine = get_sqlalchemy_engine()
        self.history = None
        self.farmer_name = "Farmer"
        self.activities_df = self._load_activity_names()
        self.load_history()

    def _load_activity_names(self):
        try:
            # Try to load from local CSV since DB permissions might block table creation
            csv_path = os.path.join(os.path.dirname(__file__), 'activity.csv')
            if os.path.exists(csv_path):
                return pd.read_csv(csv_path)
        except:
            pass
        return None

    def load_history(self):
        query = text("""
            SELECT 
                crm_customer_name, 
                crm_phone_number, 
                village_name, 
                land_type, 
                created_date, 
                activity as activity_id, 
                crop_name, 
                product_name,
                status
            FROM advantaplancards
            WHERE crm_phone_number = :phone
            ORDER BY created_date DESC
        """)
        
        with self.engine.connect() as conn:
            self.history = pd.read_sql(query, conn, params={"phone": self.farmer_phone})
            if not self.history.empty:
                self.farmer_name = self.history.iloc[0]['crm_customer_name'] or "Farmer"
                
                # Manual Join with Activity Names
                if self.activities_df is not None:
                    # activity column in advantaplancards is ID
                    self.activities_df['activity_id'] = self.activities_df['activity_id'].astype(str)
                    self.history['activity_id'] = self.history['activity_id'].astype(str)
                    self.history = self.history.merge(
                        self.activities_df[['activity_id', 'activity_name']], 
                        on='activity_id', 
                        how='left'
                    )
                else:
                    self.history['activity_name'] = self.history['activity_id']


    def get_basic_anchors(self):
        if self.history.empty:
            return None
        
        latest = self.history.iloc[0]
        first = self.history.iloc[-1]
        
        return {
            "name": self.farmer_name,
            "phone": self.farmer_phone,
            "village": latest['village_name'],
            "landholding": latest['land_type'] or "Not specified",
            "first_contact": first['created_date'].strftime("%Y-%m-%d") if first['created_date'] else "N/A",
            "is_on_whatsapp": "Yes" # Placeholder, would check if phone is valid for WA
        }

    def get_relationship_depth(self):
        if self.history.empty:
            return "Stranger", "No history available."
        
        total_interactions = len(self.history)
        now = datetime.now().astimezone()
        recent_interactions = self.history[self.history['created_date'] > (now - timedelta(days=90))]
        
        depth_val = "Shallow"
        recency_val = "Cold"

        
        # Calculate Depth
        individual_interactions = sum(1 for _, row in self.history.iterrows() if get_activity_category(str(row['activity_name'])) in ['individual', 'demo'])
        
        if individual_interactions >= 3:
            depth_val = "Deep and Personal"
        elif total_interactions > 1:
            depth_val = "Broad but Shallow"
        
        # Calculate Recency
        last_interaction_date = self.history.iloc[0]['created_date']
        days_since_last = (datetime.now().astimezone() - last_interaction_date).days if last_interaction_date else 999
        
        if days_since_last < 30:
            recency_val = "Warm"
        elif days_since_last < 180:
            recency_val = "Cooling"
        else:
            recency_val = "Cold"
            
        summary = f"This relationship is **{depth_val}** and currently **{recency_val}**."
        if depth_val == "Deep and Personal":
            summary += " You have had several one-on-one sessions or demos recently."
        elif depth_val == "Broad but Shallow":
            summary += " Most interactions have been in group settings."
            
        return depth_val, recency_val, summary

    def get_interaction_rhythm(self):
        if self.history.empty:
            return "N/A", "Unknown"
            
        last_interaction_date = self.history.iloc[0]['created_date']
        days_since_last = (datetime.now().astimezone() - last_interaction_date).days if last_interaction_date else 999
        
        if days_since_last < 30:
            status = "Healthy"
            desc = "Interaction frequency feels healthy and active."
        elif days_since_last < 60:
            status = "Due"
            desc = "A follow-up might be due soon to keep the momentum."
        else:
            status = "Overdue"
            desc = "This farmer hasn't been engaged in a while. Restarting might be needed."
            
        return status, desc

    def get_crop_product_history(self):
        if self.history.empty:
            return []
            
        records = []
        # Unique crops and products
        seen_items = set()
        
        # Reverse history to show journey
        for _, row in self.history.iloc[::-1].iterrows():
            item = f"{row['crop_name']} - {row['product_name']}"
            if item not in seen_items:
                records.append({
                    "date": row['created_date'].strftime("%Y-%m-%d") if row['created_date'] else "N/A",
                    "crop": row['crop_name'],
                    "product": row['product_name'],
                    "activity": row['activity_name']
                })
                seen_items.add(item)
                
        return records

    def get_narrative(self):
        if self.history.empty:
            return "No previous relationship records found for this farmer."
            
        first_date = self.history.iloc[-1]['created_date'].strftime("%B %Y")
        last_act = self.history.iloc[0]['activity_name']
        last_date = self.history.iloc[0]['created_date'].strftime("%d %b %Y")
        count = len(self.history)
        
        narrative = f"You first met {self.farmer_name} in {first_date}. "
        narrative += f"Since then, there have been {count} touchpoints. "
        
        last_cat = get_activity_category(str(last_act))
        if last_cat == 'group':
            narrative += f"The last time you saw him was at a {last_act} on {last_date}. Since it was a group setting, he might not have felt personally engaged."
        elif last_cat == 'demo':
            narrative += f"He participated in a {last_act} on {last_date}, showing serious interest in testing the product."
        else:
            narrative += f"The last interaction was an {last_act} on {last_date}, which was a personal touchpoint."
            
        return narrative

    def get_nudges(self):
        nudges = []
        if self.history.empty:
            return ["Identify the key crops this farmer grows to start the relationship."]
            
        last_act = self.history.iloc[0]['activity_name']
        last_cat = get_activity_category(str(last_act))
        
        if last_cat == 'group':
            nudges.append("The last interaction was a group meeting. Consider a 1-to-1 visit to deepen the bond.")
        
        # Check if they had a demo but no follow up
        demo_acts = self.history[self.history['activity_name'].str.contains('Demo', case=False, na=False)]
        if not demo_acts.empty:
            last_demo_date = demo_acts.iloc[0]['created_date']
            if (datetime.now().astimezone() - last_demo_date).days > 30:
                nudges.append(f"It's been a while since the last {demo_acts.iloc[0]['activity_name']}. Check on the crop results.")
                
        # Influence
        if len(self.history) > 5:
            nudges.append("This farmer is a frequent participant. He might have significant influence in the village.")
            
        return nudges

if __name__ == "__main__":
    # Test with a phone number if found in logs
    fi = FarmerIntelligence("9900887766") # Dummy
    print(fi.get_narrative())
