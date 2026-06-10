import streamlit as st
from services.database_service import delete_pet
import textwrap

def render_pet_card(pet, show_actions=True, custom_class=""):
    """
    Renders a premium pet card using HTML/CSS styles.
    Includes actions to trigger delete, view care details, or edit.
    """
    gender_symbol = "♂️" if pet['gender'].lower() == "male" else "♀️"
    avatar_emoji = "🐶" if pet['species'].lower() == "dog" else "🐱"
    
    card_html = textwrap.dedent(f"""
    <div class="glass-card {custom_class}">
        <div style="display: flex; align-items: center; gap: 16px; margin-bottom: 15px;">
            <div style="font-size: 2.5rem; background: rgba(255, 255, 255, 0.05); width: 60px; height: 60px; display: flex; align-items: center; justify-content: center; border-radius: 50%; border: 1px solid rgba(255, 255, 255, 0.1);">
                {avatar_emoji}
            </div>
            <div>
                <h3 style="margin: 0; font-size: 1.5rem; font-weight: 600; color: #ffffff;">{pet['name']} <span style="font-size: 1.1rem; opacity: 0.8;">{gender_symbol}</span></h3>
                <span style="color: #f97316; font-size: 0.875rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.05em;">{pet['species']} • {pet['breed']}</span>
            </div>
        </div>
        
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; margin-bottom: 15px; border-top: 1px solid rgba(255, 255, 255, 0.05); padding-top: 12px;">
            <div>
                <span class="small-gray-text">Age</span>
                <div style="font-weight: 500; font-size: 1.1rem; color: #ffffff;">{pet['age']} { "year" if pet['age'] == 1 else "years" }</div>
            </div>
            <div>
                <span class="small-gray-text">Weight</span>
                <div style="font-weight: 500; font-size: 1.1rem; color: #ffffff;">{pet['weight']} kg</div>
            </div>
            <div>
                <span class="small-gray-text">Owner</span>
                <div style="font-weight: 500; font-size: 0.95rem; color: #ffffff;">{pet['owner_name']}</div>
            </div>
            <div>
                <span class="small-gray-text">ID Reference</span>
                <div style="font-weight: 500; font-size: 0.95rem; color: #ffffff;">#PA-{pet['id']:03d}</div>
            </div>
        </div>
    </div>
    """)
    
    st.html(card_html)
    
    if show_actions:
        col1, col2 = st.columns(2)
        with col1:
            # We can store pet selection in session state to open details or schedule vaccinations
            if st.button("📋 AI Care Plan", key=f"care_btn_{pet['id']}", use_container_width=True):
                st.session_state['selected_pet_id'] = pet['id']
                st.session_state['active_tab'] = "Dashboard"  # Switch tab via app state
                st.rerun()
        with col2:
            if st.button("🗑️ Delete Profile", key=f"del_btn_{pet['id']}", use_container_width=True):
                delete_pet(pet['id'])
                st.success(f"Deleted profile for {pet['name']}")
                st.rerun()
