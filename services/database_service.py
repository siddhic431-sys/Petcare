import sqlite3
import os
from datetime import datetime, timedelta

def get_db_path():
    """Gets the absolute path to the SQLite database file."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_dir = os.path.join(base_dir, 'database')
    os.makedirs(db_dir, exist_ok=True)
    return os.path.join(db_dir, 'pets.db')

def get_connection():
    """Creates a database connection and returns it."""
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # Returns rows as dictionary-like objects
    return conn

def init_db():
    """Initializes the database schema and seeds sample data if empty."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            species TEXT NOT NULL,
            breed TEXT,
            age INTEGER,
            weight REAL,
            gender TEXT,
            owner_name TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vaccinations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pet_id INTEGER NOT NULL,
            vaccine_name TEXT NOT NULL,
            due_date TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            notes TEXT,
            FOREIGN KEY (pet_id) REFERENCES pets (id) ON DELETE CASCADE
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ai_recommendations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pet_id INTEGER NOT NULL,
            recommendation_type TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (pet_id) REFERENCES pets (id) ON DELETE CASCADE
        )
    ''')
    
    conn.commit()
    
    # Check if database needs seeding
    cursor.execute("SELECT COUNT(*) FROM pets")
    count = cursor.fetchone()[0]
    
    if count == 0:
        seed_db(cursor)
        
    conn.commit()
    conn.close()

def seed_db(cursor):
    """Seeds the database with high-quality demo data."""
    # Seed Pets
    pets_data = [
        ("Max", "Dog", "Golden Retriever", 3, 32.5, "Male", "Alex Johnson"),
        ("Luna", "Cat", "Siamese", 2, 4.2, "Female", "Sarah Parker"),
        ("Rocky", "Dog", "French Bulldog", 1, 11.0, "Male", "David Smith")
    ]
    
    pet_ids = []
    for pet in pets_data:
        cursor.execute('''
            INSERT INTO pets (name, species, breed, age, weight, gender, owner_name)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', pet)
        pet_ids.append(cursor.lastrowid)
        
    # Seed Vaccinations
    today = datetime.now()
    
    # Vaccines for Max (Dog, 3 yrs)
    max_id = pet_ids[0]
    vaccines_max = [
        ("Rabies Vaccine", (today + timedelta(days=5)).strftime("%Y-%m-%d"), "Pending", "Annual booster due"),
        ("DHPP Booster", (today - timedelta(days=60)).strftime("%Y-%m-%d"), "Completed", "Administered at PetHealth Clinic"),
        ("Bordetella", (today + timedelta(days=45)).strftime("%Y-%m-%d"), "Pending", "Required for boarding")
    ]
    
    # Vaccines for Luna (Cat, 2 yrs)
    luna_id = pet_ids[1]
    vaccines_luna = [
        ("FVRCP Booster", (today + timedelta(days=12)).strftime("%Y-%m-%d"), "Pending", "Routine 3-year booster"),
        ("Feline Leukemia (FeLV)", (today - timedelta(days=120)).strftime("%Y-%m-%d"), "Completed", "Completed initial series"),
        ("Rabies Vaccine", (today + timedelta(days=90)).strftime("%Y-%m-%d"), "Pending", "Standard annual booster")
    ]
    
    # Vaccines for Rocky (Dog, 1 yr)
    rocky_id = pet_ids[2]
    vaccines_rocky = [
        ("DHPP Initial", (today - timedelta(days=200)).strftime("%Y-%m-%d"), "Completed", "Puppy series completed"),
        ("Rabies Vaccine", (today + timedelta(days=150)).strftime("%Y-%m-%d"), "Pending", "First annual rabies due"),
        ("Leptospirosis", (today + timedelta(days=20)).strftime("%Y-%m-%d"), "Pending", "Highly recommended for outdoor dogs")
    ]
    
    all_vaccines = []
    for vac in vaccines_max:
        all_vaccines.append((max_id,) + vac)
    for vac in vaccines_luna:
        all_vaccines.append((luna_id,) + vac)
    for vac in vaccines_rocky:
        all_vaccines.append((rocky_id,) + vac)
        
    cursor.executemany('''
        INSERT INTO vaccinations (pet_id, vaccine_name, due_date, status, notes)
        VALUES (?, ?, ?, ?, ?)
    ''', all_vaccines)

    # Seed AI Recommendations
    recommendations = [
        (max_id, "Nutrition", "Given Max's breed (Golden Retriever) and current weight (32.5 kg), maintain a diet high in Omega-3 fatty acids to support joint health. Golden Retrievers are prone to hip dysplasia. Limit treats to prevent obesity, which stresses their joints.", today.strftime("%Y-%m-%d")),
        (max_id, "Exercise", "Max has high energy levels. Provide at least 60-90 minutes of daily physical activity, combining brisk walks and retrieve games to keep his joints active and mind stimulated.", today.strftime("%Y-%m-%d")),
        (luna_id, "Grooming", "Luna is a Siamese cat. Brush her short coat once a week to remove loose hair and distribute skin oils. Siamese cats can be vocal about grooming, so make it a positive bonding experience with treats.", today.strftime("%Y-%m-%d")),
        (rocky_id, "Precautions", "As a French Bulldog, Rocky is a brachycephalic breed. Monitor him closely during hot weather as Frenchies overheat easily. Avoid heavy exercise in temperatures above 25°C (77°F). Use a harness instead of a collar to protect his windpipe.", today.strftime("%Y-%m-%d"))
    ]
    
    cursor.executemany('''
        INSERT INTO ai_recommendations (pet_id, recommendation_type, content, created_at)
        VALUES (?, ?, ?, ?)
    ''', recommendations)

# --- Pet CRUD Functions ---

def add_pet(name, species, breed, age, weight, gender, owner_name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO pets (name, species, breed, age, weight, gender, owner_name)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (name, species, breed, age, weight, gender, owner_name))
    pet_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return pet_id

def get_all_pets():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pets")
    rows = cursor.fetchall()
    pets = [dict(row) for row in rows]
    conn.close()
    return pets

def get_pet(pet_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pets WHERE id = ?", (pet_id,))
    row = cursor.fetchone()
    pet = dict(row) if row else None
    conn.close()
    return pet

def update_pet(pet_id, name, species, breed, age, weight, gender, owner_name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE pets
        SET name = ?, species = ?, breed = ?, age = ?, weight = ?, gender = ?, owner_name = ?
        WHERE id = ?
    ''', (name, species, breed, age, weight, gender, owner_name, pet_id))
    conn.commit()
    conn.close()

def delete_pet(pet_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM vaccinations WHERE pet_id = ?", (pet_id,))
    cursor.execute("DELETE FROM ai_recommendations WHERE pet_id = ?", (pet_id,))
    cursor.execute("DELETE FROM pets WHERE id = ?", (pet_id,))
    conn.commit()
    conn.close()

# --- Vaccination CRUD Functions ---

def add_vaccination(pet_id, vaccine_name, due_date, status="Pending", notes=""):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO vaccinations (pet_id, vaccine_name, due_date, status, notes)
        VALUES (?, ?, ?, ?, ?)
    ''', (pet_id, vaccine_name, due_date, status, notes))
    vac_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return vac_id

def get_vaccinations_for_pet(pet_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM vaccinations WHERE pet_id = ? ORDER BY due_date ASC", (pet_id,))
    rows = cursor.fetchall()
    vaccinations = [dict(row) for row in rows]
    conn.close()
    return vaccinations

def get_all_upcoming_vaccinations():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT v.*, p.name as pet_name, p.breed as pet_breed, p.species as pet_species
        FROM vaccinations v
        JOIN pets p ON v.pet_id = p.id
        WHERE v.status = 'Pending'
        ORDER BY v.due_date ASC
    ''')
    rows = cursor.fetchall()
    vaccinations = [dict(row) for row in rows]
    conn.close()
    return vaccinations

def update_vaccination_status(vac_id, status):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE vaccinations
        SET status = ?
        WHERE id = ?
    ''', (status, vac_id))
    conn.commit()
    conn.close()

def delete_vaccination(vac_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM vaccinations WHERE id = ?", (vac_id,))
    conn.commit()
    conn.close()

# --- AI Recommendation CRUD Functions ---

def add_recommendation(pet_id, recommendation_type, content):
    conn = get_connection()
    cursor = conn.cursor()
    created_at = datetime.now().strftime("%Y-%m-%d")
    cursor.execute('''
        INSERT INTO ai_recommendations (pet_id, recommendation_type, content, created_at)
        VALUES (?, ?, ?, ?)
    ''', (pet_id, recommendation_type, content, created_at))
    conn.commit()
    conn.close()

def get_recommendations_for_pet(pet_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM ai_recommendations WHERE pet_id = ? ORDER BY created_at DESC", (pet_id,))
    rows = cursor.fetchall()
    recommendations = [dict(row) for row in rows]
    conn.close()
    return recommendations

def get_latest_recommendations(limit=5):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT r.*, p.name as pet_name
        FROM ai_recommendations r
        JOIN pets p ON r.pet_id = p.id
        ORDER BY r.created_at DESC, r.id DESC
        LIMIT ?
    ''', (limit,))
    rows = cursor.fetchall()
    recommendations = [dict(row) for row in rows]
    conn.close()
    return recommendations
