import streamlit as st
import os
import pandas as pd
from datetime import datetime
from components.sidebar import render_sidebar
from components.vaccination_card import render_vaccine_row
from services.database_service import get_all_pets, get_vaccinations_for_pet, add_vaccination

# Set page config
st.set_page_config(page_title="PetCare Assistant - Vaccination Tracker", page_icon="💉", layout="wide", initial_sidebar_state="expanded")

# Inject Custom CSS
css_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'styles.css')
if os.path.exists(css_path):
    with open(css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Render common sidebar
render_sidebar()

# Title
st.markdown('<h1 class="gradient-title">💉 Vaccination Tracker</h1>', unsafe_allow_html=True)
st.markdown("<p style='font-size: 1.15rem; color: #94a3b8; margin-top: -10px; margin-bottom: 25px;'>Track upcoming booster schedules, log administered vaccines, and view pet medical timelines.</p>", unsafe_allow_html=True)

pets = get_all_pets()

if not pets:
    st.warning("⚠️ No pets registered yet. Please go to 'Pet Profiles' to register a pet before tracking vaccinations.")
else:
    # Page layout columns
    col_schedule, col_add = st.columns([1.5, 1])
    
    with col_schedule:
        st.subheader("📅 Immunization Schedule")
        
        # Filter by pet
        pet_names = ["All Pets"] + [p['name'] for p in pets]
        selected_filter = st.selectbox("Filter by Pet", pet_names)
        
        # Get matching vaccinations
        all_vacs = []
        if selected_filter == "All Pets":
            for p in pets:
                vacs = get_vaccinations_for_pet(p['id'])
                for v in vacs:
                    v['pet_name'] = p['name']
                all_vacs.extend(vacs)
        else:
            selected_pet = next(p for p in pets if p['name'] == selected_filter)
            vacs = get_vaccinations_for_pet(selected_pet['id'])
            for v in vacs:
                v['pet_name'] = selected_pet['name']
            all_vacs = vacs
            
        if all_vacs:
            # Sort by due date
            all_vacs.sort(key=lambda x: x['due_date'])
            
            # Display vaccine list
            for v in all_vacs:
                st.markdown(f"**Pet: {v.get('pet_name', 'Pet')}**")
                render_vaccine_row(v)
        else:
            st.info("No vaccinations logged for the selected filter.")
            
    with col_add:
        st.subheader("➕ Log Vaccination Record")
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        
        with st.form("log_vac_form"):
            selected_pet_name = st.selectbox("Select Pet*", [p['name'] for p in pets])
            target_pet = next(p for p in pets if p['name'] == selected_pet_name)
            
            vaccine_name = st.text_input("Vaccine Name*", placeholder="e.g. Rabies Vaccine")
            
            # Date Picker
            due_date = st.date_input("Due Date*", min_value=datetime.today())
            
            status = st.selectbox("Initial Status", ["Pending", "Completed"])
            notes = st.text_area("Notes", placeholder="e.g. Administered at central clinic")
            
            submitted = st.form_submit_button("💾 Log Vaccine")
            
            if submitted:
                if not vaccine_name:
                    st.error("Please fill in vaccine name.")
                else:
                    due_date_str = due_date.strftime("%Y-%m-%d")
                    add_vaccination(
                        pet_id=target_pet['id'],
                        vaccine_name=vaccine_name,
                        due_date=due_date_str,
                        status=status,
                        notes=notes
                    )
                    st.success(f"Successfully logged '{vaccine_name}' for {selected_pet_name}!")
                    st.rerun()
                    
        st.markdown('</div>', unsafe_allow_html=True)
