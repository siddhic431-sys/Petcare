import streamlit as st
import os
from components.sidebar import render_sidebar

# Set page config
st.set_page_config(page_title="PetCare Assistant - About & Tech Stack", page_icon="💡", layout="wide")

# Inject Custom CSS
css_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'styles.css')
if os.path.exists(css_path):
    with open(css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Render common sidebar
render_sidebar()

# Title
st.markdown('<h1 class="gradient-title">💡 About PetCare Assistant</h1>', unsafe_allow_html=True)
st.markdown("<p style='font-size: 1.15rem; color: #94a3b8; margin-top: -10px; margin-bottom: 25px;'>A startup-ready, AI-driven wellness ecosystem for modern pet owners.</p>", unsafe_allow_html=True)

col1, col2 = st.columns([1.2, 1])

with col1:
    st.markdown("""
        <div class="glass-card" style="line-height: 1.7;">
            <h3 style="color: #fb923c; margin-top: 0;">🚀 Project Vision</h3>
            <p>
                <strong>PetCare Assistant</strong> is an AI-powered platform designed to democratize expert-level pet care advice. By combining computer vision breed identification, intelligent symptoms assessment, and persistent health logs, we enable pet owners to make informed decisions about their pets' immediate health needs.
            </p>
            <p>
                This MVP is designed for rapid hackathon deployment, featuring a high-performance SQLite backend, interactive Plotly visualization layers, and dual-mode Google Gemini API bindings (enabling live generation or offline simulated testing).
            </p>
        </div>
        
        <div class="glass-card" style="line-height: 1.7;">
            <h3 style="color: #14b8a6; margin-top: 0;">🛠️ Tech Stack & Integrations</h3>
            <ul>
                <li><strong>Framework:</strong> Streamlit (Premium customized glassmorphism dashboard overlay)</li>
                <li><strong>Language & Core:</strong> Python 3.10+ & SQLite3</li>
                <li><strong>Generative AI:</strong> Google Gemini API (<code>gemini-1.5-flash</code>)</li>
                <li><strong>Visualizations:</strong> Plotly Express & Pandas</li>
                <li><strong>Image Processing:</strong> Pillow (PIL)</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
        <div class="glass-card" style="line-height: 1.7;">
            <h3 style="color: #6366f1; margin-top: 0;">👥 Team Separation of Concerns</h3>
            <p>To avoid git merge conflicts during development, the application is divided into distinct modular layers:</p>
            <div style="background: rgba(255,255,255,0.02); padding: 12px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.05); margin-bottom: 12px;">
                <strong>💻 Developer 1: Backend / AI Services</strong>
                <ul style="margin: 4px 0 0 0; padding-left: 20px;">
                    <li><code>services/database_service.py</code> (SQLite schemas, seeder)</li>
                    <li><code>services/breed_service.py</code> (Gemini Vision + simulation)</li>
                    <li><code>services/ai_recommendation_service.py</code> (Care planner)</li>
                    <li><code>services/symptom_service.py</code> (Urgency matcher)</li>
                    <li><code>services/vaccination_service.py</code> (Scheduler limits)</li>
                </ul>
            </div>
            <div style="background: rgba(255,255,255,0.02); padding: 12px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);">
                <strong>🎨 Developer 2: Frontend / UI Design</strong>
                <ul style="margin: 4px 0 0 0; padding-left: 20px;">
                    <li><code>pages/</code> (Page templates & wizard tabs)</li>
                    <li><code>components/</code> (HTML cards, sidebar, charts, tables)</li>
                    <li><code>assets/styles.css</code> (Custom UI stylesheet design system)</li>
                </ul>
            </div>
        </div>

        <div class="glass-card" style="line-height: 1.7;">
            <h3 style="color: #ec4899; margin-top: 0;">🔮 Future Product Roadmap</h3>
            <ul>
                <li>📅 Live veterinary appointment booking engine</li>
                <li>💊 Daily medication alarms & push notification relays</li>
                <li>🍎 Nutrition plan customization with calorie-counter scanner</li>
                <li>⌚ Smart collar / Wearable health sync integrations (IoT)</li>
                <li>🌍 Multilingual interface localizations (Spanish, French, etc.)</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)
