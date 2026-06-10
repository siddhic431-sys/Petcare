import sys
import os

# Add project root directory to python path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
st.set_page_config(page_title="PetCare Assistant", page_icon="🐾", layout="wide", initial_sidebar_state="expanded")
from services.database_service import init_db


# 1. Initialize SQLite Database Schema & Seed Data
init_db()

# 2. Define all Application Page Nodes
dashboard_page = st.Page(
    "pages/dashboard.py", 
    title="Dashboard", 
    icon="📊", 
    default=True
)

breed_identifier_page = st.Page(
    "pages/breed_identifier.py", 
    title="Breed Identifier", 
    icon="🔍"
)

pet_profile_page = st.Page(
    "pages/pet_profile.py", 
    title="Pet Profiles", 
    icon="🐾"
)

vaccination_tracker_page = st.Page(
    "pages/vaccination_tracker.py", 
    title="Vaccination Tracker", 
    icon="💉"
)

symptom_checker_page = st.Page(
    "pages/symptom_checker.py", 
    title="Symptom Checker", 
    icon="🏥"
)


# 3. Initialize Navigation Router
# If active tab redirect has been set from actions, load it
if 'active_tab' in st.session_state:
    tab_map = {
        "Dashboard": dashboard_page,
        "Breed Identifier": breed_identifier_page,
        "Pet Profiles": pet_profile_page,
        "Vaccination Tracker": vaccination_tracker_page,
        "Symptom Checker": symptom_checker_page
    }
    target = tab_map.get(st.session_state['active_tab'])
    if target:
        # Clear the state and let navigation switch
        del st.session_state['active_tab']
        pg = st.navigation([dashboard_page, breed_identifier_page, pet_profile_page, vaccination_tracker_page, symptom_checker_page])
        # Force select
        st.session_state["_selected_page"] = target
        
# Set up default navigation layout
pg = st.navigation({
    "Health Dashboard": [dashboard_page, pet_profile_page],
    "AI Assistant": [breed_identifier_page, symptom_checker_page],
    "Information": [vaccination_tracker_page]
})

pg.run()
