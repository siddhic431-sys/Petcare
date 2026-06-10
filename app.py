import sys
import os

# Add project root directory to python path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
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

about_page = st.Page(
    "pages/about.py", 
    title="About", 
    icon="💡"
)

# 3. Initialize Navigation Router
# If active tab redirect has been set from actions, load it
if 'active_tab' in st.session_state:
    tab_map = {
        "Dashboard": dashboard_page,
        "Breed ID": breed_identifier_page,
        "Profiles": pet_profile_page,
        "Vaccines": vaccination_tracker_page,
        "Symptoms": symptom_checker_page,
        "About": about_page
    }
    target = tab_map.get(st.session_state['active_tab'])
    if target:
        # Clear the state and let navigation switch
        del st.session_state['active_tab']
        pg = st.navigation([dashboard_page, breed_identifier_page, pet_profile_page, vaccination_tracker_page, symptom_checker_page, about_page])
        # Force select
        st.session_state["_selected_page"] = target
        
# Set up default navigation layout
pg = st.navigation({
    "Health Dashboard": [dashboard_page, pet_profile_page],
    "AI Assitant": [breed_identifier_page, symptom_checker_page],
    "Information": [vaccination_tracker_page, about_page]
})

pg.run()
