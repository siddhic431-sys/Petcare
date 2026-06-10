import streamlit as st
import textwrap
from services.vaccination_service import calculate_days_until_due
from services.database_service import get_all_pets, get_all_upcoming_vaccinations

def render_health_summary():
    """
    Queries database and renders overall system metrics
    (total pets, overdue vaccines, and active warning alerts).
    """
    pets = get_all_pets()
    total_pets = len(pets)
    
    upcoming_vacs = get_all_upcoming_vaccinations()
    
    overdue_count = 0
    due_soon_count = 0
    alerts = []
    
    for vac in upcoming_vacs:
        days = calculate_days_until_due(vac['due_date'])
        pet_name = vac.get('pet_name', 'Pet')
        
        if days < 0:
            overdue_count += 1
            alerts.append({
                "type": "danger",
                "message": f"🚨 <strong>{pet_name}</strong>: <strong>{vac['vaccine_name']}</strong> is overdue by {-days} days! (Due: {vac['due_date']})"
            })
        elif days <= 7:
            due_soon_count += 1
            alerts.append({
                "type": "warning",
                "message": f"⚠️ <strong>{pet_name}</strong>: <strong>{vac['vaccine_name']}</strong> due in {days} days. (Due: {vac['due_date']})"
            })

    # Render metrics in columns
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.html(textwrap.dedent(f"""
            <div class="metric-card metric-card-total">
                <div class="metric-value" style="background: linear-gradient(135deg, #fb923c 0%, #f97316 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{total_pets}</div>
                <div class="metric-label">🐾 Total Pets</div>
            </div>
        """))
        
    with col2:
        st.html(textwrap.dedent(f"""
            <div class="metric-card metric-card-overdue">
                <div class="metric-value" style="background: linear-gradient(135deg, #f87171 0%, #ef4444 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{overdue_count}</div>
                <div class="metric-label">🚨 Overdue Vaccines</div>
            </div>
        """))
        
    with col3:
        st.html(textwrap.dedent(f"""
            <div class="metric-card metric-card-due">
                <div class="metric-value" style="background: linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{due_soon_count}</div>
                <div class="metric-label">⏳ Due in 7 Days</div>
            </div>
        """))

    # Render alerts below
    if alerts:
        st.subheader("🔔 Active Health Alerts")
        for alert in alerts:
            alert_class = "custom-alert-danger" if alert['type'] == "danger" else "custom-alert-warning"
            st.html(textwrap.dedent(f"""
                <div class="custom-alert {alert_class}">
                    {alert['message']}
                </div>
            """))
    else:
        st.html(textwrap.dedent("""
            <div class="glass-card" style="border-left: 4px solid #10b981; padding: 16px; text-align: center; color: #10b981;">
                ✅ All pets are up-to-date with their vaccinations! No active health alerts.
            </div>
        """))
