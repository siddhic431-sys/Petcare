from datetime import datetime
from services.database_service import add_vaccination

RECOMMENDED_DOG_VACCINES = [
    {"name": "Rabies Vaccine", "interval_months": 12, "notes": "Core vaccine. Required by law in most areas."},
    {"name": "DHPP Booster", "interval_months": 24, "notes": "Core vaccine. Protects against Distemper, Hepatitis, Parvovirus, and Parainfluenza."},
    {"name": "Bordetella", "interval_months": 12, "notes": "Highly recommended if dog visits boarding, parks, or groomers."},
    {"name": "Leptospirosis", "interval_months": 12, "notes": "Protects against bacterial infection from wildlife urine. Highly recommended for outdoor dogs."}
]

RECOMMENDED_CAT_VACCINES = [
    {"name": "Rabies Vaccine", "interval_months": 12, "notes": "Core vaccine. Protects against rabies virus."},
    {"name": "FVRCP Booster", "interval_months": 24, "notes": "Core vaccine. Protects against rhinotracheitis, calicivirus, and panleukopenia."},
    {"name": "Feline Leukemia (FeLV)", "interval_months": 12, "notes": "Recommended for cats that go outdoors or live with outdoor cats."}
]

def get_recommended_vaccines(species):
    """Returns standard recommended vaccines for Dog or Cat."""
    if species.lower() == "dog":
        return RECOMMENDED_DOG_VACCINES
    elif species.lower() == "cat":
        return RECOMMENDED_CAT_VACCINES
    return []

def calculate_days_until_due(due_date_str):
    """Calculates number of days between today and the vaccine due date."""
    try:
        due_date = datetime.strptime(due_date_str, "%Y-%m-%d")
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        delta = due_date - today
        return delta.days
    except Exception as e:
        print(f"Error parsing date {due_date_str}: {e}")
        return 999

def get_vaccine_status_info(due_date_str, is_completed):
    """
    Returns status metadata:
    - Label (Completed, Overdue, Due Soon, Scheduled)
    - Color code (green, red, orange, blue)
    - Alert level (0: normal, 1: due soon, 2: overdue)
    """
    if is_completed:
        return {"label": "Completed", "color": "green", "level": 0, "bootstrap_color": "success"}
        
    days = calculate_days_until_due(due_date_str)
    if days < 0:
        return {"label": f"Overdue by {-days} days", "color": "red", "level": 2, "bootstrap_color": "danger"}
    elif days <= 7:
        return {"label": f"Due in {days} days", "color": "orange", "level": 1, "bootstrap_color": "warning"}
    else:
        return {"label": f"Scheduled (in {days} days)", "color": "blue", "level": 0, "bootstrap_color": "info"}

def schedule_default_vaccines(pet_id, species):
    """Automatically populates recommended upcoming vaccines for a newly registered pet."""
    from datetime import datetime, timedelta
    
    vaccines = get_recommended_vaccines(species)
    today = datetime.now()
    
    for vac in vaccines:
        # Schedule the first booster 30 days from now as a demo starting point
        due_date = (today + timedelta(days=30)).strftime("%Y-%m-%d")
        add_vaccination(
            pet_id=pet_id,
            vaccine_name=vac["name"],
            due_date=due_date,
            status="Pending",
            notes=vac["notes"]
        )
