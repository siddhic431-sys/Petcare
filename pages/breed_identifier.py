import streamlit as st
import os
import time
import textwrap
from components.sidebar import render_sidebar
from components.upload_widget import render_upload_widget, render_scanning_preview
from services.breed_service import identify_breed
from services.database_service import add_pet
from services.vaccination_service import schedule_default_vaccines

# Set page config
st.set_page_config(page_title="PetCare Assistant - Breed Identifier", page_icon="🔍", layout="wide", initial_sidebar_state="expanded")

# Inject Custom CSS
css_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'styles.css')
if os.path.exists(css_path):
    with open(css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Render common sidebar
render_sidebar()

# Title
st.markdown('<h1 class="gradient-title">🔍 AI Breed Identifier</h1>', unsafe_allow_html=True)
st.markdown("<p style='font-size: 1.15rem; color: #94a3b8; margin-top: -10px; margin-bottom: 25px;'>Upload a photo of your dog or cat, or select a sample preset below, to identify the breed and view traits.</p>", unsafe_allow_html=True)

col_upload, col_result = st.columns([1, 1.2])

with col_upload:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("📸 Pet Photo Input")
    image, filename = render_upload_widget()
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Render preview
    if image:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("<span class='small-gray-text'>Image Preview</span>", unsafe_allow_html=True)
        # Determine if we show a scanning overlay
        if st.button("🚀 Identify Breed", use_container_width=True):
            st.session_state['run_analysis'] = True
            
        if st.session_state.get('run_analysis', False):
            render_scanning_preview(image)
        else:
            st.image(image, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

with col_result:
    if image and st.session_state.get('run_analysis', False):
        st.markdown('<div class="glass-card glass-card-teal">', unsafe_allow_html=True)
        st.subheader("🧬 AI Vision Analysis")
        
        # Show animated logging steps
        log_placeholder = st.empty()
        log_steps = [
            "🔍 Analyzing image pixels...",
            "🧬 Running contour and pattern extraction...",
            "🛰️ Querying breed knowledge bank..."
        ]
        
        for step in log_steps:
            log_placeholder.markdown(f"<p style='color: #14b8a6;'>{step}</p>", unsafe_allow_html=True)
            time.sleep(0.6)
            
        log_placeholder.empty()
        
        # Run classification
        api_key = st.session_state.get('gemini_api_key')
        use_sim = st.session_state.get('use_simulation', True)
        
        # Identify
        result = identify_breed(image, api_key=api_key, use_simulation=use_sim, filename=filename)
        
        # Clear analysis trigger
        st.session_state['run_analysis'] = False
        
        # Save result to session state to prevent losing it on page interactions
        st.session_state['last_breed_result'] = result
        
    # Show last result if it exists
    if 'last_breed_result' in st.session_state:
        result = st.session_state['last_breed_result']
        
        st.html(textwrap.dedent(f"""
            <h2 style='margin-top: 0; color: #ffffff;'>Breed: <span style='color: #fb923c;'>{result['breed']}</span></h2>
            <div style="display: flex; align-items: center; gap: 15px; margin-bottom: 20px;">
                <span class="badge badge-success" style="font-size: 1rem; padding: 6px 16px;">Confidence: {result['confidence']}%</span>
                <span class="badge badge-info" style="font-size: 1rem; padding: 6px 16px;">Species: {result['species']}</span>
            </div>
        """))
        
        # Display traits
        st.markdown("##### Key Characteristics")
        traits_html = " ".join([f"<span class='badge badge-warning' style='margin-right: 8px; margin-bottom: 8px; font-size: 0.85rem;'>✨ {t}</span>" for t in result['characteristics']])
        st.markdown(traits_html, unsafe_allow_html=True)
        
        st.markdown("---")
        
        st.html(textwrap.dedent(f"""
            <p style="line-height: 1.6; font-size: 1.05rem;">{result['description']}</p>
            <div style="display: grid; grid-template-columns: 1fr; gap: 12px; margin-top: 15px;">
                <div style="background: rgba(255,255,255,0.02); padding: 12px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);">
                    <strong>🧼 Grooming:</strong> {result['grooming']}
                </div>
                <div style="background: rgba(255,255,255,0.02); padding: 12px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);">
                    <strong>🏃 Exercise:</strong> {result['exercise']}
                </div>
                <div style="background: rgba(255,255,255,0.02); padding: 12px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);">
                    <strong>⚠️ Health Precautions:</strong> {result['health_precautions']}
                </div>
            </div>
        """))
        
        st.markdown("---")
        
        # Create Pet Profile directly from identification
        st.subheader("📝 Register Identified Pet")
        with st.form("register_pet_from_id"):
            pet_name = st.text_input("Pet Name", placeholder="e.g. Buddy")
            col1, col2 = st.columns(2)
            with col1:
                age = st.number_input("Age (Years)", min_value=0, max_value=30, value=1)
                weight = st.number_input("Weight (kg)", min_value=0.1, max_value=100.0, value=5.0, step=0.1)
            with col2:
                gender = st.selectbox("Gender", ["Male", "Female"])
                owner = st.text_input("Owner Name", value="Alex Johnson")
                
            submitted = st.form_submit_button("💾 Save Pet Profile & Auto-Schedule Vaccines")
            
            if submitted:
                if not pet_name:
                    st.error("Please enter a pet name.")
                else:
                    new_id = add_pet(
                        name=pet_name,
                        species=result['species'],
                        breed=result['breed'],
                        age=int(age),
                        weight=float(weight),
                        gender=gender,
                        owner_name=owner
                    )
                    # Automatically schedule default vaccines
                    schedule_default_vaccines(new_id, result['species'])
                    
                    st.success(f"Added {pet_name} to profiles! Core vaccinations have been automatically scheduled.")
                    time.sleep(1.0)
                    st.rerun()
                    
        st.markdown('</div>', unsafe_allow_html=True)
    elif not image:
        st.info("ℹ️ Select a sample pet preset or upload a picture to run the identification model.")
