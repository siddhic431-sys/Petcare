import streamlit as st
import os
from PIL import Image
from services.database_service import get_all_pets, get_all_upcoming_vaccinations
from services.vaccination_service import calculate_days_until_due
from config import GEMINI_API_KEY, GEMINI_USE_SIMULATION

def render_sidebar():
    """Renders the common sidebar with branding, quick stats, and helpful tips."""
    logo_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'logo.png')

    st.sidebar.markdown("""
        <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 12px;">
            <span style="font-size: 1.6rem; font-weight: 800; background: linear-gradient(135deg, #fb923c 0%, #db2777 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">PetCare Assistant</span>
        </div>
    """, unsafe_allow_html=True)

    if os.path.exists(logo_path):
        try:
            logo_img = Image.open(logo_path)
            st.sidebar.image(logo_img, use_container_width=True)
        except Exception:
            pass

    st.sidebar.markdown("<p style='color: #94a3b8; margin-top: -10px; margin-bottom: 18px;'>Smart care routines, vaccine reminders, and breed insights in one place.</p>", unsafe_allow_html=True)
    st.sidebar.markdown("---")

    mode_label = "Live AI Enabled" if GEMINI_API_KEY and not GEMINI_USE_SIMULATION else "Simulation Mode"
    mode_description = "Live care generation is active." if GEMINI_API_KEY and not GEMINI_USE_SIMULATION else "Offline simulation is active. Set GEMINI_API_KEY to enable live AI."

    st.sidebar.markdown(f"""
        <div class="glass-card" style="padding: 14px 16px; margin-bottom: 18px;">
            <strong style="display:block; margin-bottom: 6px; color: #ffffff;">AI Mode</strong>
            <span style="color: #cbd5e1; font-size: 0.95rem;">{mode_label}</span><br />
            <span style="color: #94a3b8; font-size: 0.9rem;">{mode_description}</span>
        </div>
    """, unsafe_allow_html=True)

    st.sidebar.subheader("🚀 Quick Navigation")
    nav_items = [
        ("Dashboard", "Dashboard"),
        ("Pet Profiles", "Pet Profiles"),
        ("Breed Identifier", "Breed Identifier"),
        ("Symptom Checker", "Symptom Checker"),
        ("Vaccination Tracker", "Vaccination Tracker")
    ]
    for label, page_key in nav_items:
        if st.sidebar.button(label, key=f"nav_{page_key}"):
            st.session_state["active_tab"] = page_key
            st.experimental_rerun()

    st.sidebar.markdown("---")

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

        st.sidebar.markdown(f"""
            <div class="glass-card" style="padding: 18px 16px; margin-bottom: 16px;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                    <span style="color: #94a3b8;">Registered Pets</span>
                    <strong style="font-size: 1.2rem;">{total_pets}</strong>
                </div>
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                    <span style="color: #fda4af;">Overdue Vaccines</span>
                    <strong style="color: #f87171;">{overdue_count}</strong>
                </div>
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="color: #fde68a;">Due Soon (7d)</span>
                    <strong style="color: #fbbf24;">{due_soon_count}</strong>
                </div>
            </div>
            <div class="glass-card" style="padding: 18px 16px; border: 1px solid rgba(59, 130, 246, 0.18);">
                <h4 style="margin: 0 0 10px 0; color: #ffffff;">Quick Tip</h4>
                <p style="color: #cbd5e1; margin: 0; line-height: 1.5;">Use a centered, well-lit pet photo for better breed matches. Save the profile after identification for automatic vaccine scheduling.</p>
            </div>
        """, unsafe_allow_html=True)
    except Exception:
        st.sidebar.info("Database loading... please wait.")

    st.sidebar.markdown("---")
    st.sidebar.caption("PetCare v1.0.0")
