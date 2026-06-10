import streamlit as st
import os
from components.sidebar import render_sidebar
from components.pet_card import render_pet_card
from services.database_service import get_all_pets, add_pet
from services.vaccination_service import schedule_default_vaccines

# Set page config
st.set_page_config(page_title="PetCare Assistant - Pet Profiles", page_icon="🐾", layout="wide", initial_sidebar_state="expanded")

# Inject Custom CSS
css_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'styles.css')
if os.path.exists(css_path):
    with open(css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Render common sidebar
render_sidebar()

# Title
st.markdown('<h1 class="gradient-title">🐾 Pet Profiles</h1>', unsafe_allow_html=True)
st.markdown("<p style='font-size: 1.15rem; color: #94a3b8; margin-top: -10px; margin-bottom: 25px;'>Manage your registered pets and their medical statistics.</p>", unsafe_allow_html=True)

# Layout: List existing profiles on the left, Add form on the right
col_list, col_form = st.columns([1.5, 1])

with col_list:
    st.subheader("📋 Registered Pets")
    pets = get_all_pets()
    
    if pets:
        # Display registered pets in a grid
        # We render 2 cards per row if possible, or stacked
        for pet in pets:
            render_pet_card(pet)
    else:
        st.info("No pets registered yet. Complete the form on the right to add a pet profile!")

with col_form:
    st.subheader("➕ Register New Pet")
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    
    with st.form("add_pet_form"):
        name = st.text_input("Pet Name*", placeholder="e.g. Max")
        species = st.selectbox("Species*", ["Dog", "Cat"])
        
        # Suggested breeds for ease of use
        suggested_dog_breeds = ["Golden Retriever", "French Bulldog", "German Shepherd", "Poodle", "Labrador", "Chihuahua", "Mixed Breed"]
        suggested_cat_breeds = ["Siamese", "Persian", "Maine Coon", "Bengal", "Ragdoll", "Domestic Shorthair", "Mixed Breed"]
        
        breed_options = suggested_dog_breeds if species == "Dog" else suggested_cat_breeds
        breed = st.selectbox("Breed*", breed_options)
        
        col1, col2 = st.columns(2)
        with col1:
            age = st.number_input("Age (Years)*", min_value=0, max_value=30, value=2)
            weight = st.number_input("Weight (kg)*", min_value=0.1, max_value=100.0, value=10.0, step=0.1)
        with col2:
            gender = st.selectbox("Gender*", ["Male", "Female"])
            owner_name = st.text_input("Owner Name*", placeholder="e.g. Sarah Parker")
            
        submitted = st.form_submit_button("💾 Register Pet Profile")
        
        if submitted:
            if not name or not owner_name:
                st.error("Please fill in all fields marked with *")
            else:
                pet_id = add_pet(
                    name=name,
                    species=species,
                    breed=breed,
                    age=int(age),
                    weight=float(weight),
                    gender=gender,
                    owner_name=owner_name
                )
                
                # Auto-schedule default vaccines
                schedule_default_vaccines(pet_id, species)
                
                st.success(f"Added profile for {name}! Default vaccination schedule has been set.")
                st.rerun()
                
    st.markdown('</div>', unsafe_allow_html=True)
