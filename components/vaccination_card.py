import streamlit as st
from services.vaccination_service import get_vaccine_status_info
from services.database_service import update_vaccination_status, delete_vaccination

import textwrap

def render_vaccine_row(vac, show_actions=True):
    """
    Renders a vaccine status row with styled badges.
    Includes toggle button to complete the vaccination.
    """
    is_completed = vac['status'].lower() == "completed"
    status_info = get_vaccine_status_info(vac['due_date'], is_completed)
    
    # Render glassmorphic card for vaccine
    badge_class = f"badge-{status_info['bootstrap_color']}"
    notes_section = f"<p style='margin: 8px 0 0 0; font-size: 0.85rem; color: #94a3b8; font-style: italic;'>Note: {vac['notes']}</p>" if vac['notes'] else ""
    
    card_html = textwrap.dedent(f"""
    <div class="glass-card" style="padding: 16px; margin-bottom: 12px; border-left: 4px solid {status_info['color']} !important;">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 8px;">
            <div>
                <h4 style="margin: 0; font-size: 1.15rem; font-weight: 600; color: #ffffff;">{vac['vaccine_name']}</h4>
                <span style="font-size: 0.85rem; color: #94a3b8;">Due Date: <strong>{vac['due_date']}</strong></span>
            </div>
            <span class="badge {badge_class}">{status_info['label']}</span>
        </div>
        {notes_section}
    </div>
    """)
    
    st.html(card_html)
    
    if show_actions:
        col1, col2 = st.columns([3, 1])
        with col1:
            if not is_completed:
                if st.button("✅ Mark Completed", key=f"complete_vac_{vac['id']}", use_container_width=True):
                    update_vaccination_status(vac['id'], "Completed")
                    st.success(f"Vaccination '{vac['vaccine_name']}' completed!")
                    st.rerun()
            else:
                if st.button("↩️ Revert to Pending", key=f"revert_vac_{vac['id']}", use_container_width=True):
                    update_vaccination_status(vac['id'], "Pending")
                    st.success(f"Vaccination '{vac['vaccine_name']}' status set to pending.")
                    st.rerun()
        with col2:
            if st.button("🗑️", key=f"del_vac_{vac['id']}", use_container_width=True, help="Delete record"):
                delete_vaccination(vac['id'])
                st.success("Record deleted.")
                st.rerun()
