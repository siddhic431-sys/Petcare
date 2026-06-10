import streamlit as st
import os
import time
from components.sidebar import render_sidebar
from services.symptom_service import check_symptoms
from services.database_service import get_all_pets

# Set page config
st.set_page_config(page_title="PetCare Assistant - Symptom Checker", page_icon="🏥", layout="wide", initial_sidebar_state="expanded")

# Inject Custom CSS
css_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'styles.css')
if os.path.exists(css_path):
    with open(css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Render common sidebar
render_sidebar()

# Title
st.markdown('<h1 class="gradient-title">🏥 AI-Powered Symptom Checker</h1>', unsafe_allow_html=True)
st.markdown("<p style='font-size: 1.15rem; color: #94a3b8; margin-top: -10px; margin-bottom: 25px;'>Input symptoms to receive instant health advice, potential causes, and urgency recommendations.</p>", unsafe_allow_html=True)

# Layout columns
col_inputs, col_results = st.columns([1, 1.2])

pets = get_all_pets()

with col_inputs:
    st.subheader("📋 Symptom Survey")
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    
    with st.form("symptom_form"):
        # Select Profile or Enter Manually
        use_registered = False
        pet_choice = "Manual Entry"
        
        if pets:
            options = ["Manual Entry"] + [p['name'] for p in pets]
            pet_choice = st.selectbox("Select Registered Pet (Optional)", options)
            if pet_choice != "Manual Entry":
                use_registered = True
                
        if use_registered:
            target_pet = next(p for p in pets if p['name'] == pet_choice)
            species = target_pet['species']
            breed = target_pet['breed']
            age = target_pet['age']
            st.info(f"Checking symptoms for: **{target_pet['name']}** ({species}, {breed}, {age} yrs)")
        else:
            species = st.selectbox("Species", ["Dog", "Cat"])
            breed = st.text_input("Breed", placeholder="e.g. Mixed Breed")
            age = st.number_input("Age (Years)", min_value=0, max_value=30, value=2)
            
        # Select Symptoms checklist
        dog_symptoms = ["Vomiting", "Diarrhea", "Lethargy", "Loss of Appetite", "Coughing", "Sneezing", "Runny Nose", "Limping", "Fever", "Scratching", "Bloody Stool", "Difficulty Breathing"]
        cat_symptoms = ["Vomiting", "Diarrhea", "Lethargy", "Loss of Appetite", "Coughing", "Sneezing", "Scratching", "Hiding", "Excessive Grooming", "Bloody Urine", "Difficulty Breathing"]
        
        available_symptoms = dog_symptoms if species == "Dog" else cat_symptoms
        selected_symptoms = st.multiselect("Select Active Symptoms*", available_symptoms)
        
        # Severity slider
        severity = st.slider("Severity Level (1 = Mild, 10 = Severe)*", 1, 10, 3)
        
        # Duration slider
        duration = st.slider("Duration (Days)*", 1, 14, 1)
        
        submitted = st.form_submit_button("🩺 Run AI Diagnosis")
        
        if submitted:
            if not selected_symptoms:
                st.error("Please select at least one symptom.")
            else:
                st.session_state['run_symptom_check'] = True
                st.session_state['symptom_input_data'] = {
                    "species": species,
                    "breed": breed if not use_registered else target_pet['breed'],
                    "age": age if not use_registered else target_pet['age'],
                    "symptoms": selected_symptoms,
                    "severity": severity,
                    "duration": duration
                }
                
    st.markdown('</div>', unsafe_allow_html=True)

with col_results:
    if st.session_state.get('run_symptom_check', False):
        st.subheader("🩺 Diagnosis Report")
        st.markdown('<div class="glass-card glass-card-teal">', unsafe_allow_html=True)
        
        with st.spinner("Analyzing symptoms and computing emergency indices..."):
            inputs = st.session_state['symptom_input_data']
            result = check_symptoms(
                species=inputs['species'],
                breed=inputs['breed'],
                age=inputs['age'],
                symptoms_list=inputs['symptoms'],
                severity_score=inputs['severity'],
                duration_days=inputs['duration'],
                api_key=st.session_state.get('gemini_api_key'),
                use_simulation=st.session_state.get('use_simulation', True)
            )
            
        # Store report to state to persist
        st.session_state['last_symptom_report'] = result
        st.session_state['run_symptom_check'] = False
        
    if 'last_symptom_report' in st.session_state:
        report = st.session_state['last_symptom_report']
        
        # Color coding for Urgency
        urgency = report['urgency_level']
        if urgency.lower() == "emergency":
            alert_style = "background-color: rgba(239, 68, 68, 0.15); color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.4);"
            alert_label = "🚨 CRITICAL / EMERGENCY"
        elif urgency.lower() == "medium":
            alert_style = "background-color: rgba(245, 158, 11, 0.15); color: #f59e0b; border: 1px solid rgba(245, 158, 11, 0.4);"
            alert_label = "⚠️ MEDIUM URGENCY"
        else:
            alert_style = "background-color: rgba(16, 185, 129, 0.15); color: #10b981; border: 1px solid rgba(16, 185, 129, 0.4);"
            alert_label = "✅ LOW URGENCY"
            
        st.markdown(f"""
            <div style="padding: 16px; border-radius: 12px; margin-bottom: 20px; text-align: center; font-weight: 700; font-size: 1.25rem; {alert_style}">
                {alert_label}
            </div>
        """, unsafe_allow_html=True)
        
        col_causes, col_actions = st.columns(2)
        
        with col_causes:
            st.markdown("##### 🔍 Potential Causes")
            causes_list = "".join([f"<li>{c}</li>" for c in report['possible_causes']])
            st.markdown(f"<ul style='line-height: 1.6;'>{causes_list}</ul>", unsafe_allow_html=True)
            
        with col_actions:
            st.markdown("##### 📋 Recommended Actions")
            actions_list = "".join([f"<li>{a}</li>" for a in report['recommended_actions']])
            st.markdown(f"<ul style='line-height: 1.6;'>{actions_list}</ul>", unsafe_allow_html=True)
            
        st.markdown("---")
        
        st.markdown("##### ⚠️ Emergency Red Flags")
        st.markdown("<p style='color: #ef4444; font-size: 0.9rem;'>If your pet exhibits any of the following, seek immediate emergency veterinary care:</p>", unsafe_allow_html=True)
        warnings_list = "".join([f"<li>{w}</li>" for w in report['emergency_warnings']])
        st.markdown(f"<ul style='line-height: 1.6; color: #fca5a5;'>{warnings_list}</ul>", unsafe_allow_html=True)
        
        # Professional Disclaimer Box
        st.markdown("""
            <div style="background-color: rgba(239, 68, 68, 0.08); border: 1px solid rgba(239, 68, 68, 0.15); border-left: 4px solid #ef4444; padding: 12px; border-radius: 8px; margin-top: 20px; font-size: 0.825rem; color: #fca5a5; line-height: 1.5;">
                <strong>⚠️ Disclaimer:</strong> This symptom checker is powered by AI and smart rule matching. It is intended for early guidance and educational purposes only. It is <strong>NOT</strong> a substitute for professional veterinary advice, diagnosis, or treatment. Always consult a licensed veterinarian if your pet is sick or injured.
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("ℹ️ Fill out the symptom survey on the left and click '🩺 Run AI Diagnosis' to view details.")
