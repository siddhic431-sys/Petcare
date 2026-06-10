import google.generativeai as genai
import json
import time
from config import GEMINI_API_KEY, GEMINI_USE_SIMULATION

def check_symptoms(species, breed, age, symptoms_list, severity_score, duration_days, api_key=None, use_simulation=None):
    """
    Evaluates pet symptoms.
    Uses Gemini API if a key is provided and simulation is disabled,
    otherwise falls back to rule-based classification.
    """
    api_key = api_key or GEMINI_API_KEY
    if use_simulation is None:
        use_simulation = GEMINI_USE_SIMULATION or not bool(api_key)

    symptoms_text = ", ".join(symptoms_list)
    
    if not use_simulation and api_key:
        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            prompt = f"""
            You are a veterinary assistant. A user has reported the following symptoms for their pet:
            - Species: {species}
            - Breed: {breed}
            - Age: {age} years
            - Symptoms: {symptoms_text}
            - Severity (1-10): {severity_score}
            - Duration: {duration_days} days

            Analyze this case and provide:
            1. Urgency Level: Choose ONLY from: 'Low', 'Medium', 'Emergency'
            2. Possible Causes: List 2-3 potential causes. Be clear that these are possibilities, not a diagnosis.
            3. Recommended Actions: Practical next steps (diet, home observation, calling the clinic).
            4. Emergency Warning Signs: General red flags that warrant an immediate ER trip (e.g., pale gums, labored breathing).

            Format your entire response as a raw JSON object with these exact keys:
            {{
                "urgency_level": "Low" or "Medium" or "Emergency",
                "possible_causes": ["Cause 1", "Cause 2", "Cause 3"],
                "recommended_actions": ["Action 1", "Action 2", "Action 3"],
                "emergency_warnings": ["Warning 1", "Warning 2", "Warning 3"]
            }}
            Do not wrap the JSON in markdown code blocks like ```json ... ```. Just return the raw JSON string.
            """
            
            response = model.generate_content(prompt)
            text = response.text.strip()
            
            if text.startswith("```"):
                text = text.replace("```json", "", 1).replace("```", "", 1).strip()
                
            result = json.loads(text)
            return result
        except Exception as e:
            print(f"Gemini API Symptom Checker Error: {e}")
            # fall through to simulation
            
    # Simulation / Fallback Mode
    time.sleep(1.8)  # Simulate API delay
    
    # Analyze symptoms to determine urgency
    symptoms_lower = [s.lower() for s in symptoms_list]
    
    # Baseline calculations
    urgency = "Low"
    causes = []
    actions = []
    warnings = [
        "Inability to breathe or labored breathing (panting heavily)",
        "Gums that are blue, pale, or white",
        "Loss of consciousness, collapse, or seizures",
        "Uncontrolled bleeding or severe pain"
    ]
    
    # 1. High Urgency Checks
    if (any(x in symptoms_lower for x in ["blood", "bleeding", "difficulty breathing", "seizure", "collapse", "unconscious"]) or 
        severity_score >= 8 or 
        (any(x in symptoms_lower for x in ["vomiting", "fever"]) and duration_days >= 3)):
        urgency = "Emergency"
        causes = [
            "Gastrointestinal obstruction (swallowed foreign object)",
            "Severe systemic infection or toxicity (poisoning)",
            "Acute internal trauma or cardiovascular distress"
        ]
        actions = [
            "Contact your nearest Veterinary Emergency Room immediately.",
            "Do NOT induce vomiting unless explicitly instructed by a vet.",
            "Keep your pet calm, warm, and transport them safely."
        ]
        
    # 2. Medium Urgency Checks
    elif (any(x in symptoms_lower for x in ["vomiting", "diarrhea", "lethargy", "fever", "limping", "loss of appetite"]) or 
          severity_score >= 4 or 
          duration_days >= 2):
        urgency = "Medium"
        causes = [
            "Dietary indiscretion (eating spoiled food or trash)",
            "Mild viral or bacterial gastroenteritis",
            "Musculoskeletal strain or mild injury (causing limping)"
        ]
        actions = [
            "Monitor food and water intake. Consider fasting for 6-12 hours for vomiting/diarrhea (dogs only, consult vet for cats).",
            "Offer a bland diet (boiled chicken breast and plain white rice) in small amounts.",
            "Schedule an appointment with your regular veterinarian within 24-48 hours if symptoms persist."
        ]
        
    # 3. Low Urgency
    else:
        urgency = "Low"
        causes = [
            "Mild seasonal allergies or environmental sensitivity",
            "Dry skin or minor external parasite (e.g. fleas)",
            "Transient mild fatigue"
        ]
        actions = [
            "Inspect your pet's skin and coat for redness, fleas, or ticks.",
            "Ensure they have access to fresh water and are eating normally.",
            "Monitor closely. If symptoms worsen or last more than 3 days, call your vet."
        ]
        
    return {
        "urgency_level": urgency,
        "possible_causes": causes,
        "recommended_actions": actions,
        "emergency_warnings": warnings
    }
