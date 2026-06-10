import streamlit as st
import os
from PIL import Image
from services.database_service import get_all_pets, get_all_upcoming_vaccinations
from services.vaccination_service import calculate_days_until_due

def render_sidebar():
    """Renders the common sidebar with branding, stats, and API settings."""
    # Custom logo and branding
    logo_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'logo.png')
    
    st.sidebar.markdown("""
        <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 15px;">
            <span style="font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #fb923c 0%, #db2777 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">PetCare Assistant</span>
        </div>
    """, unsafe_allow_html=True)
    
    if os.path.exists(logo_path):
        try:
            logo_img = Image.open(logo_path)
            st.sidebar.image(logo_img, use_container_width=True)
        except Exception:
            pass
            
    st.sidebar.markdown("*Your AI-Powered Pet Care Companion*")
    st.sidebar.markdown("---")

    # API Configuration Section
    st.sidebar.subheader("⚙️ Settings")
    
    # Initialize session state variables if not exist
    if 'use_simulation' not in st.session_state:
        st.session_state['use_simulation'] = True
    if 'gemini_api_key' not in st.session_state:
        st.session_state['gemini_api_key'] = ""
        
    use_sim = st.sidebar.checkbox(
        "Simulation / Demo Mode", 
        value=st.session_state['use_simulation'],
        help="Runs AI features using offline smart simulations without requiring an API key."
    )
    st.session_state['use_simulation'] = use_sim
    
    # API key field (disabled when simulation is checked)
    api_key_help = "Required for live Google Gemini API analyses."
    api_key = st.sidebar.text_input(
        "Google Gemini API Key",
        value=st.session_state['gemini_api_key'],
        type="password",
        disabled=use_sim,
        placeholder="AI key starts with AIzaSy..." if use_sim else "Enter Gemini Key",
        help=api_key_help
    )
    st.session_state['gemini_api_key'] = api_key
    
    if not use_sim and not api_key:
        st.sidebar.warning("⚠️ Enter Gemini API Key or enable Simulation Mode.")
        
    st.sidebar.markdown("---")
    
    # Quick Stats Section
    st.sidebar.subheader("📊 Quick Stats")
    
    try:
        pets = get_all_pets()
        total_pets = len(pets)
        
        upcoming_vac = get_all_upcoming_vaccinations()
        overdue_count = 0
        due_soon_count = 0
        
        for v in upcoming_vac:
            days = calculate_days_until_due(v['due_date'])
            if days < 0:
                overdue_count += 1
            elif days <= 7:
                due_soon_count += 1
                
        # Format HTML layout for sidebar stats
        st.sidebar.markdown(f"""
            <div style="display: flex; flex-direction: column; gap: 8px;">
                <div style="display: flex; justify-content: space-between;">
                    <span>Registered Pets:</span>
                    <strong>{total_pets}</strong>
                </div>
                <div style="display: flex; justify-content: space-between;">
                    <span>Overdue Vaccines:</span>
                    <strong style="color: #ef4444;">{overdue_count}</strong>
                </div>
                <div style="display: flex; justify-content: space-between;">
                    <span>Due Soon (7d):</span>
                    <strong style="color: #f59e0b;">{due_soon_count}</strong>
                </div>
            </div>
        """, unsafe_allow_html=True)
    except Exception as e:
        st.sidebar.info("Database loading...")
        
    st.sidebar.markdown("---")
    st.sidebar.caption("v1.0.0 | Dev Team 1 & 2")
