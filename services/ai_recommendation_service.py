import google.generativeai as genai
import json
import time
from config import GEMINI_API_KEY, GEMINI_USE_SIMULATION
from services.database_service import add_recommendation, get_recommendations_for_pet

def get_recommendations(pet, api_key=None, use_simulation=None):
    """
    Generates care recommendations for a pet.
    Checks cache in the database first. If empty, queries Gemini API or runs simulation,
    then saves to database cache.
    """
    pet_id = pet['id']
    name = pet['name']
    species = pet['species']
    breed = pet['breed']
    age = pet['age']
    weight = pet['weight']
    gender = pet['gender']

    # 1. Check if we already have recommendations cached
    cached = get_recommendations_for_pet(pet_id)
    if cached:
        # Reformat cached records into a dict by type
        result = {}
        for rec in cached:
            result[rec['recommendation_type'].lower()] = rec['content']
        # If we have all four core sections, return them
        if all(k in result for k in ['nutrition', 'exercise', 'grooming', 'precautions']):
            return result

    api_key = api_key or GEMINI_API_KEY
    if use_simulation is None:
        use_simulation = GEMINI_USE_SIMULATION or not bool(api_key)

    # 2. Generate new recommendations
    nutrition_content = ""
    exercise_content = ""
    grooming_content = ""
    precautions_content = ""

    if not use_simulation and api_key:
        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            prompt = f"""
            Provide a comprehensive, professional, custom care plan for a {age}-year-old {gender} {species} of breed '{breed}', weighing {weight} kg.
            
            Format your entire response as a raw JSON object with these exact keys:
            {{
                "nutrition": "Detail daily calorie needs (e.g. RER calculation), recommended diet types, frequency, and special nutritional focus.",
                "exercise": "Describe daily exercise needs, play activities, duration (e.g. mins/day), and mental stimulation based on breed/age.",
                "grooming": "Specify grooming schedules, brushing needs, bathing frequencies, nail trims, and dental/ear care requirements.",
                "precautions": "Identify breed-specific health risks, temperature sensitivities, and recommended preventive veterinary exams."
            }}
            Do not wrap the JSON in markdown code blocks like ```json ... ```. Just return the raw JSON string.
            """
            
            response = model.generate_content(prompt)
            text = response.text.strip()
            
            if text.startswith("```"):
                text = text.replace("```json", "", 1).replace("```", "", 1).strip()
                
            data = json.loads(text)
            nutrition_content = data.get("nutrition", "")
            exercise_content = data.get("exercise", "")
            grooming_content = data.get("grooming", "")
            precautions_content = data.get("precautions", "")
            
        except Exception as e:
            print(f"Gemini API Recommendation Error: {e}")
            # fall back to simulation
            use_simulation = True

    if use_simulation:
        time.sleep(1.5)  # Simulate network request
        
        # Smart offline calculator for calorie needs
        # Resting Energy Requirement (RER) calculation: 70 * (weight^0.75)
        try:
            rer = int(70 * (float(weight) ** 0.75))
            # Maintenance factor depending on age/activity (standard: 1.2 to 1.6)
            factor = 1.2 if float(age) > 7 else 1.6
            calories = int(rer * factor)
        except Exception:
            calories = 300 if species == "Cat" else 1000
            
        # Species/Breed specific templates
        breed_lower = breed.lower() if breed else ""
        
        if species == "Dog":
            if "retriever" in breed_lower or "labrador" in breed_lower:
                nutrition_content = f"Maintain active portion control for {name}. High risk of obesity. Feed ~{calories} kcal/day split into 2 meals. Incorporate Omega-3 fatty acids for joint support."
                exercise_content = f"Requires 60-90 minutes of daily active exercise. Golden/Lab retrievers excel at fetch, swimming, and agility training. Provide interactive food puzzles."
                grooming_content = "Brush double coat 2-3 times a week (daily during shedding seasons). Clean drop ears weekly to prevent moisture buildup and infections."
                precautions_content = "Hip & elbow dysplasia risk. Minimize intense high-jumping on hard surfaces while young. Screen for thyroid function during annual vet exams."
            elif "french" in breed_lower or "bulldog" in breed_lower:
                nutrition_content = f"Feed a grain-free, high-digestibility diet. Breed is prone to gas. Limit to ~{calories} kcal/day across 3 small meals to prevent bloat."
                exercise_content = "Keep exercise low-impact. 20-30 minutes of gentle walking daily. Avoid playing outdoors during peak heat hours (above 25°C/77°F)."
                grooming_content = "Wipe facial folds and wrinkles with hypoallergenic wipes daily. Check and clean ears weekly. Brush coat weekly with a rubber mitt."
                precautions_content = "Brachycephalic Airway Syndrome. Use a body harness instead of a neck collar to avoid trachea pressure. Highly sensitive to heat stroke."
            else:
                nutrition_content = f"Standard adult dog diet. Feed approximately {calories} kcal/day of high-quality dry kibble with a balanced protein-to-fat ratio."
                exercise_content = f"Provide 45-60 minutes of daily exercise, including walks, sniffing sessions, and basic obedience training."
                grooming_content = "Brush coat 1-2 times per week. Trim nails monthly and brush teeth at least 3 times a week."
                precautions_content = f"Routine veterinary checkups, dental cleanings, and flea/tick preventives are highly recommended for {breed}."
        else: # Cat
            if "siamese" in breed_lower:
                nutrition_content = f"High protein diet is essential to maintain lean muscle mass. Feed ~{calories} kcal/day of wet/dry mix. Ensure constant access to fresh water."
                exercise_content = "Very active and intelligent. Provide vertical spaces (cat trees), interactive laser pointers, and feather wands. Needs 20-30 mins of daily play."
                grooming_content = "Very low maintenance coat. Weekly brushing is sufficient. Clean teeth regularly as Siamese cats are prone to dental issues."
                precautions_content = "Prone to urinary tract infections (UTIs) and amyloidosis. Ensure water bowl is clean; consider a pet water fountain."
            elif "persian" in breed_lower:
                nutrition_content = f"Provide special kibble shape designed for flat-faced cats. Feed ~{calories} kcal/day. Focus on fiber-rich food to prevent hairballs."
                exercise_content = "Prefers calm lounging. Encourage play with low-intensity toys like catnip mice. 10-15 minutes of play daily is sufficient."
                grooming_content = "High maintenance. Daily thorough brushing is mandatory to prevent mats. Wipe tear stains from around eyes daily with a damp cloth."
                precautions_content = "Prone to Polycystic Kidney Disease (PKD) and respiratory congestion due to facial structure. Keep indoor air clean."
            else:
                nutrition_content = f"Balanced feline diet rich in taurine. Feed approximately {calories} kcal/day. Wet food is recommended for hydration support."
                exercise_content = "Encourage 15-20 minutes of daily interactive play with toys that mimic prey (mice, birds)."
                grooming_content = "Brush coat weekly. Trim nails every 2-3 weeks, and clean outer ears if dirt accumulates."
                precautions_content = f"Monitor for kidney health, maintain clean litter boxes to prevent UTIs, and schedule annual wellness tests."

    # 3. Save to database cache
    add_recommendation(pet_id, "Nutrition", nutrition_content)
    add_recommendation(pet_id, "Exercise", exercise_content)
    add_recommendation(pet_id, "Grooming", grooming_content)
    add_recommendation(pet_id, "Precautions", precautions_content)

    return {
        "nutrition": nutrition_content,
        "exercise": exercise_content,
        "grooming": grooming_content,
        "precautions": precautions_content
    }
