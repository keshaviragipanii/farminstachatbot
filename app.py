import streamlit as st
import pandas as pd
import os

from dotenv import load_dotenv
from rbac_core import get_user_details, get_allowed_scope
from chat_engine import get_rbac_response
from utils import get_available_models

# Load environment variables
load_dotenv()

st.set_page_config(page_title="Field Assistant Chatbot", page_icon="🤖", layout="wide")

# CSS to make it look like WhatsApp
st.markdown("""
<style>
    .stChatMessage {
        border-radius: 10px;
        padding: 10px;
    }
    .stTextInput input {
        border-radius: 20px;
    }
</style>
""", unsafe_allow_html=True)

def main():
    st.title("🤖 Field Assistant Chatbot")
    
    # Session State Initialization
    if "user_id" not in st.session_state:
        st.session_state.user_id = None
        st.session_state.user_details = None
        st.session_state.allowed_ids = []
        st.session_state.messages = []
    
    # Initialize available models
    if "available_models" not in st.session_state:
        st.session_state.available_models = get_available_models()
        # Ensure at least one model is selected as default if list is not empty
        if st.session_state.available_models:
             st.session_state.selected_model = st.session_state.available_models[0]
    
    # Login Logic
    if not st.session_state.user_id:
        c1, c2, c3 = st.columns([1, 2, 1])
        with c2:
            st.subheader("Field Force Login")
            with st.form("login_form"):
                user_id_input = st.text_input("Enter Your User ID (e.g., 1368, 1289)")
                submitted = st.form_submit_button("Login", use_container_width=True)
                
                if submitted and user_id_input:
                    with st.spinner("Verifying identity..."):
                        details = get_user_details(user_id_input)
                        
                        if details:
                            # User found, store State
                            st.session_state.user_id = user_id_input
                            st.session_state.user_details = details
                            
                            # Calculate Scope
                            scope = get_allowed_scope(user_id_input, details.get('roleid'))
                            st.session_state.allowed_ids = scope
                            
                            # Initial Greetings
                            role_name = "Manager" if len(scope) > 1 else "Field Officer"
                            
                            # Check if messages are empty to add welcome
                            if not st.session_state.messages:
                                welcome_msg = f"Hello **{details.get('first_name', 'User')}**! 👋\n\nI am your AI Assistant. Record indicates you are a **{role_name}** ({details.get('designation', '')}).\n\n"
                                if len(scope) > 1:
                                    welcome_msg += f"I can help you analyze activities for your team of **{len(scope)-1} reportees**."
                                else:
                                    welcome_msg += "I can help you track your own plans and activities."
                                    
                                st.session_state.messages.append({"role": "assistant", "content": welcome_msg})
                            
                            st.rerun()
                        else:
                            st.error("User ID not found in database.")
    
    # Chat Logic
    else:
        # Sidebar for Profile
        with st.sidebar:
            st.image("https://cdn-icons-png.flaticon.com/512/3135/3135715.png", width=100)
            st.title("Profile")
            u = st.session_state.user_details
            if u:
                st.markdown(f"**Name:** {u.get('first_name')} {u.get('last_name') or ''}")
                st.markdown(f"**ID:** {st.session_state.user_id}")
                st.markdown(f"**Designation:** {u.get('designation') or 'N/A'}")
                st.markdown(f"**Access Scope:** {len(st.session_state.allowed_ids)} Users")
            
            st.divider()
            st.subheader("Model Settings")
            if st.session_state.available_models:
                # Determine index of currently selected model
                try:
                    current_index = st.session_state.available_models.index(st.session_state.selected_model)
                except (ValueError, KeyError):
                    current_index = 0

                st.selectbox(
                    "Choose AI Model:", 
                    st.session_state.available_models,
                    index=current_index,
                    key="selected_model"
                )
            else:
                st.warning("No models found or API Error.")
            
            st.divider()
            if st.button("Logout", type="primary"):
                st.session_state.user_id = None
                st.session_state.user_details = None
                st.session_state.allowed_ids = []
                st.session_state.messages = []
                st.rerun()

        # Chat History Container
        msg_container = st.container(height=500)
        
        with msg_container:
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

        # Input Area
        if prompt := st.chat_input("Type your query here..."):
            # 1. Add User Message
            st.session_state.messages.append({"role": "user", "content": prompt})
            with msg_container:
                with st.chat_message("user"):
                    st.markdown(prompt)

            # 2. Generate AI Response
            with msg_container:
                with st.chat_message("assistant"):
                    with st.spinner("Analyzing data..."):
                        # Call Chat Engine
                        # Pass Only last few messages for history to simple text format
                        # Simplification: Just passing current query helps, but full history is better
                        # Ideally convert st.session_state.messages to string
                        history_str = "\n".join([f"{m['role']}: {m['content']}" for m in st.session_state.messages[-5:]])
                        
                        response_text = get_rbac_response(
                            prompt, 
                            st.session_state.allowed_ids, 
                            chat_history=history_str,
                            model_name=st.session_state.get("selected_model")
                        )
                        
                        st.markdown(response_text)
            
            # 3. Add AI Message to History
            st.session_state.messages.append({"role": "assistant", "content": response_text})

    # Farmer Intelligence Page
    st.sidebar.divider()
    if st.sidebar.button("Farmer Intelligence 💡", use_container_width=True):
        st.session_state.page = "intelligence"
        st.rerun()
    
    if st.sidebar.button("Back to Chat 🤖", use_container_width=True):
        st.session_state.page = "chat"
        st.rerun()

    if st.session_state.get("page") == "intelligence":
        show_intelligence_page()

def show_intelligence_page():
    from farmer_intelligence import FarmerIntelligence
    from db_connection import get_sqlalchemy_engine
    from sqlalchemy import text
    
    st.subheader("💡 Farmer Intelligence")
    st.info("This page helps you understand your relationship with the farmer better. It's like a colleague reminding you what matters.")
    
    # Farmer Search/Selection
    engine = get_sqlalchemy_engine()
    with engine.connect() as conn:
        # Get a few sample farmers from the officer's scope for demo
        ids_string = ", ".join([f"'{str(id)}'" for id in st.session_state.allowed_ids])
        query = text(f"SELECT DISTINCT crm_customer_name, crm_phone_number FROM advantaplancards WHERE assign_to IN ({ids_string}) LIMIT 5")
        farmers = conn.execute(query).fetchall()
        
    farmer_options = {f"{f[0]} ({f[1]})": f[1] for f in farmers if f[0] and f[1]}
    
    selected_farmer_label = st.selectbox("Select a Farmer:", list(farmer_options.keys()))
    
    if selected_farmer_label:
        farmer_phone = farmer_options[selected_farmer_label]
        fi = FarmerIntelligence(farmer_phone)
        
        # 1. Basic Memory Anchors
        anchors = fi.get_basic_anchors()
        if anchors:
            c1, c2, c3, c4 = st.columns(4)
            with c1: st.metric("First Contact", anchors['first_contact'])
            with c2: st.metric("Landholding", anchors['landholding'])
            with c3: st.metric("Village", anchors['village'])
            with c4: st.metric("WhatsApp?", anchors['is_on_whatsapp'])
        
        # 2. Relationship Narrative
        st.markdown("### 📖 The Farmer Story")
        st.write(fi.get_narrative())
        
        # 3. Depth & Rhythm
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### 🏺 Relationship Depth")
            depth, recency, summary = fi.get_relationship_depth()
            color = "green" if depth == "Deep and Personal" else "orange"
            st.markdown(f"<div style='padding:10px; border-radius:10px; border: 1px solid {color};'>{summary}</div>", unsafe_allow_html=True)
            
        with col2:
            st.markdown("### 💓 Interaction Rhythm")
            status, desc = fi.get_interaction_rhythm()
            color = "green" if status == "Healthy" else ("orange" if status == "Due" else "red")
            st.markdown(f"<div style='padding:10px; border-radius:10px; border: 1px solid {color};'>Status: **{status}**<br>{desc}</div>", unsafe_allow_html=True)
            
        # 4. Product Exposure
        st.markdown("### 🌾 Crop & Product Journey")
        journey = fi.get_crop_product_history()
        if journey:
            journey_df = pd.DataFrame(journey)
            st.table(journey_df)
        
        # 5. Gentle Nudges
        st.markdown("### 💡 Relationship Nudges")
        nudges = fi.get_nudges()
        for nudge in nudges:
            st.success(f"**Reminder:** {nudge}")

if __name__ == "__main__":
    main()

