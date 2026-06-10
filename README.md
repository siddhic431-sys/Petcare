# PetCare Assistant 🐾
### *AI-Powered Pet Health & Care Companion*

PetCare Assistant is an AI-powered, visually stunning wellness ecosystem for modern pet owners. It combines computer vision, generative AI, persistent database storage, and interactive data visualization into a premium dashboard to assist owners with their pets' health and well-being.

---

## 🚀 Key Features

1. **📊 Health Command Dashboard**: View high-level metrics (total pets, upcoming/overdue vaccines), active safety alerts, and dynamic analytics charts.
2. **🔍 AI Breed Identifier**: Upload an image or choose one of our sample pet presets to trigger a radar scanning sweep animation. Predicts breed, lists core traits, and offers an instant profile creation form.
3. **🏥 AI-Powered Symptom Checker**: Input active symptoms, duration, and severity scores to classify urgency (Low, Medium, or Critical/Emergency) alongside potential causes and immediate action plans.
4. **💉 Vaccination Tracker & Timeline**: Add custom vaccine logs or utilize the automated checklist scheduler based on pet species. Track pending vs. completed statuses.
5. **✨ Personalized Care Plans**: View custom daily calorie recommendations, nutrition plans, grooming schedules, and precautions.
6. **⚙️ Hybrid API Setup**: Toggle between *Simulation/Demo Mode* (completely offline, using rule-based estimators) and *Live Mode* (integrates directly with Google Gemini API using your personal API key).

---

## 🛠️ Tech Stack

- **Frontend / UI**: Streamlit (with glassmorphism UI card styling injected via CSS)
- **Database**: SQLite3 (with automatic table initialization and demo seeding)
- **Language**: Python 3.10+
- **Generative AI**: Google Gemini API (`gemini-1.5-flash` model)
- **Data & Charts**: Pandas & Plotly Express

---

## 📂 Project Directory Structure

```text
petcare-assistant/
│
├── app.py                      # Application entrypoint & page router
│
├── pages/                      # Multi-page layouts
│   ├── dashboard.py            # Main stats dashboard & care recommendations
│   ├── breed_identifier.py     # Image upload, scan anim, breed details
│   ├── symptom_checker.py      # Symptom wizard & color-coded warnings
│   ├── vaccination_tracker.py  # Immunization schedule checklists & filters
│   ├── pet_profile.py          # Pet card listings & registration form
│   └── about.py                # Tech stack & team separation summary
│
├── components/                 # Reusable UI elements
│   ├── sidebar.py              # Branding & API config sidebar
│   ├── pet_card.py             # HTML/CSS profile layout
│   ├── upload_widget.py        # File uploader and scan container
│   ├── vaccination_card.py     # Vaccine row status cards
│   ├── health_summary.py       # Metrics blocks & alert boxes
│   └── analytics_card.py       # Plotly distribution and matrix charts
│
├── services/                   # Business logic & APIs
│   ├── breed_service.py        # Vision classification & fallback
│   ├── ai_recommendation_service.py # Care plan recommendations
│   ├── symptom_service.py      # Symptom checks & urgency matrices
│   ├── vaccination_service.py  # Booster intervals & day trackers
│   └── database_service.py     # CRUD operations & connection pooler
│
├── database/
│   └── pets.db                 # SQLite database (auto-created)
│
├── assets/
│   ├── logo.png                # Generated platform logo
│   └── styles.css              # Custom styling definitions
│
├── requirements.txt            # Python dependencies
└── README.md                   # Project documentation
```

---

## ⚙️ How to Run the App

### 1. Install Dependencies
Ensure you have Python 3.10+ installed. Install the required libraries using pip:
```bash
pip install -r requirements.txt
```

### 2. Launch the Application
Run the Streamlit server from the project root:
```bash
streamlit run app.py
```

### 3. Setup Gemini API (Optional)
By default, the application runs in **Simulation Mode** using offline database presets. To enable live AI-generated results:
- Open the application in your browser.
- Uncheck the **Simulation / Demo Mode** box in the left sidebar.
- Enter your **Google Gemini API Key** in the text field.

---

## 👥 Team Separation of Concerns
To enable independent work streams and minimize merge conflicts during development, the team split responsibilities as follows:
- **Developer 1 (Backend & AI)**: Managed database connectivity, table initialization, and the API/AI recommendation routing services in `services/`.
- **Developer 2 (Frontend & Design)**: Handled layouts, visual styling overrides in `assets/styles.css`, and developed reusable card elements in `components/` and templates in `pages/`.
