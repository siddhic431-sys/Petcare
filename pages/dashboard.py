import streamlit as st
import os
import textwrap
from components.sidebar import render_sidebar
from components.health_summary import render_health_summary
from components.analytics_card import render_analytics_dashboard
from services.database_service import get_all_pets, get_recommendations_for_pet
from services.ai_recommendation_service import get_recommendations

# Set page layout first
st.set_page_config(page_title="PetCare Assistant - Dashboard", page_icon="🐾", layout="wide", initial_sidebar_state="expanded")

# Inject Custom CSS
css_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'styles.css')
if os.path.exists(css_path):
    with open(css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Render common sidebar
render_sidebar()

# Main page content
st.markdown('<h1 class="gradient-title">🐾 Your AI-Powered Pet Care Companion</h1>', unsafe_allow_html=True)
st.markdown("<p style='font-size: 1.15rem; color: #94a3b8; margin-top: -10px; margin-bottom: 25px;'>PetCare Assistant keeps track of your pet's wellness, vaccinations, and breed-specific intelligence.</p>", unsafe_allow_html=True)

# 1. Health Summary
render_health_summary()

st.markdown("---")

# 2. Dynamic AI Recommendations Section
st.subheader("💡 Personalized AI Care Recommendations")

pets = get_all_pets()

if pets:
    # Choose which pet's AI plan to view
    pet_names = [p['name'] for p in pets]
    
    # Check if a pet was selected via redirect from Pet Profiles
    default_idx = 0
    if 'selected_pet_id' in st.session_state:
        for i, p in enumerate(pets):
            if p['id'] == st.session_state['selected_pet_id']:
                default_idx = i
                break
        # Reset state after using it so user can change selection
        del st.session_state['selected_pet_id']
        
    selected_name = st.selectbox("Select Pet Profile", pet_names, index=default_idx)
    selected_pet = next(p for p in pets if p['name'] == selected_name)
    
    st.markdown(f"Displaying care plan for **{selected_pet['name']}** ({selected_pet['breed']})")
    
    # Load or generate recommendations
    recs = get_recommendations_for_pet(selected_pet['id'])
    
    if not recs:
        col_btn, _ = st.columns([1, 3])
        with col_btn:
            if st.button(f"✨ Generate AI Care Plan for {selected_pet['name']}", use_container_width=True):
                with st.spinner("Analyzing breed characteristics and generating guidelines..."):
                    get_recommendations(
                        selected_pet, 
                        api_key=st.session_state.get('gemini_api_key'), 
                        use_simulation=st.session_state.get('use_simulation', True)
                    )
                st.success("AI Care Plan generated!")
                st.rerun()
    else:
        # Display recommendations in 4 beautiful glass cards
        # Convert list of rows to dictionary by type
        rec_dict = {r['recommendation_type'].lower(): r['content'] for r in recs}
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.html(textwrap.dedent(f"""
                <div class="glass-card">
                    <h4 style="color: #fb923c; margin-top: 0;">🥗 Nutrition Advice</h4>
                    <p style="line-height: 1.6;">{rec_dict.get('nutrition', 'No data available.')}</p>
                </div>
                <div class="glass-card">
                    <h4 style="color: #14b8a6; margin-top: 0;">🛁 Grooming Schedule</h4>
                    <p style="line-height: 1.6;">{rec_dict.get('grooming', 'No data available.')}</p>
                </div>
            """))
            
        with col2:
            st.html(textwrap.dedent(f"""
                <div class="glass-card">
                    <h4 style="color: #6366f1; margin-top: 0;">🏃 Exercise Guidelines</h4>
                    <p style="line-height: 1.6;">{rec_dict.get('exercise', 'No data available.')}</p>
                </div>
                <div class="glass-card">
                    <h4 style="color: #ec4899; margin-top: 0;">⚠️ Health Precautions</h4>
                    <p style="line-height: 1.6;">{rec_dict.get('precautions', 'No data available.')}</p>
                </div>
            """))
            
            # Allow regenerating
            if st.button("🔄 Regenerate AI Care Plan", key="regen_care"):
                from services.database_service import get_connection
                # Clear recommendations for this pet
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM ai_recommendations WHERE pet_id = ?", (selected_pet['id'],))
                conn.commit()
                conn.close()
                
                with st.spinner("Re-generating plan..."):
                    get_recommendations(
                        selected_pet,
                        api_key=st.session_state.get('gemini_api_key'),
                        use_simulation=st.session_state.get('use_simulation', True)
                    )
                st.success("Plan updated!")
                st.rerun()
else:
    st.warning("⚠️ No pets registered. Please go to 'Pet Profiles' page to add your first pet profile!")

st.markdown("---")

# 3. Analytics Dashboard Graphs
render_analytics_dashboard()
