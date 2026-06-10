import google.generativeai as genai
from PIL import Image
import json
import random
import time
from config import GEMINI_API_KEY, GEMINI_USE_SIMULATION

# Pre-defined mock database of breeds for simulation/fallback mode
MOCK_BREED_DATA = {
    "Dog": {
        "Golden Retriever": {
            "confidence": 94,
            "characteristics": ["Friendly", "Intelligent", "Family-friendly", "Playful"],
            "grooming": "Moderate (Weekly brushing required)",
            "exercise": "High (60-90 mins daily)",
            "health_precautions": "Prone to hip dysplasia and ear infections. Keep ears clean and dry.",
            "description": "The Golden Retriever is a sturdy, muscular dog of medium size, famous for the dense, lustrous coat of gold that gives the breed its name."
        },
        "French Bulldog": {
            "confidence": 91,
            "characteristics": ["Affectionate", "Easygoing", "Quiet", "Adaptable"],
            "grooming": "Low (Occasional brushing)",
            "exercise": "Low to Moderate (20-30 mins daily)",
            "health_precautions": "Brachycephalic (flat-faced). Sensitive to heat and strenuous exercise. Use a harness.",
            "description": "The French Bulldog is a small, compact companion breed known for its large 'bat ears', muscular build, and affectionate nature."
        },
        "German Shepherd": {
            "confidence": 93,
            "characteristics": ["Loyal", "Confident", "Courageous", "Smart"],
            "grooming": "Moderate (Regular brushing)",
            "exercise": "High (90+ mins daily)",
            "health_precautions": "High risk of hip and elbow dysplasia. Maintain a healthy weight and exercise regularly.",
            "description": "Generally considered dogkind's finest all-purpose worker, the German Shepherd Dog is a large, agile, muscular dog of noble character."
        },
        "Poodle": {
            "confidence": 89,
            "characteristics": ["Active", "Highly Intelligent", "Proud", "Hypoallergenic"],
            "grooming": "High (Professional grooming every 6 weeks)",
            "exercise": "Moderate to High (45-60 mins daily)",
            "health_precautions": "Susceptible to eye conditions and ear infections. Keep ears clean.",
            "description": "Whether Standard, Miniature, or Toy, and either black, white, or apricot, the Poodle stands proud among dog breeds."
        }
    },
    "Cat": {
        "Siamese": {
            "confidence": 92,
            "characteristics": ["Vocal", "Social", "Affectionate", "Active"],
            "grooming": "Low (Short coat, minimal brushing)",
            "exercise": "Moderate (Requires active play)",
            "health_precautions": "Prone to amyloidosis and dental diseases. Regular teeth cleaning is recommended.",
            "description": "The Siamese cat is one of the first distinctly recognized breeds of Asian cat. They are highly communicative, intelligent, and deeply attached to their owners."
        },
        "Persian": {
            "confidence": 88,
            "characteristics": ["Sweet", "Gentle", "Quiet", "Dignified"],
            "grooming": "High (Daily brushing to prevent mats)",
            "exercise": "Low (Prefers lounging)",
            "health_precautions": "Flat face can cause breathing difficulties and eye tearing. Wipe eyes daily.",
            "description": "The Persian is a long-haired breed of cat characterized by its round face and short muzzle. They are quiet, sweet cats that thrive in calm environments."
        },
        "Maine Coon": {
            "confidence": 90,
            "characteristics": ["Friendly", "Gentle Giant", "Playful", "Intelligent"],
            "grooming": "Moderate to High (Brushing 2-3 times a week)",
            "exercise": "Moderate (Enjoys interactive play)",
            "health_precautions": "Prone to Hypertrophic Cardiomyopathy (HCM) and hip dysplasia. Schedule regular vet checkups.",
            "description": "The Maine Coon is a large domesticated cat breed. It is one of the oldest natural breeds in North America, known for its size, bushy tail, and friendly temperament."
        }
    }
}

def identify_breed(image, api_key=None, use_simulation=None, filename=""):
    """
    Identifies the pet breed from an image.
    Uses Gemini Vision API if a key is provided and simulation is disabled,
    otherwise falls back to rule-based mock classification.
    """
    api_key = api_key or GEMINI_API_KEY
    if use_simulation is None:
        use_simulation = GEMINI_USE_SIMULATION or not bool(api_key)

    if not use_simulation and api_key:
        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            prompt = """
            Analyze the pet in this image. You must identify:
            1. Species: Cat or Dog
            2. Breed: What is the primary breed? (e.g. Golden Retriever, Siamese, etc.)
            3. Confidence score: Estimate how confident you are (percentage between 50-99).
            4. Key Characteristics: List 3-4 main characteristics of this breed.
            5. Grooming needs: Short summary of grooming requirements.
            6. Exercise needs: Short summary of exercise requirements.
            7. Health precautions: Key health precautions for this breed.
            8. Brief Description: A 1-2 sentence description of the breed.

            Format your entire response as a raw JSON object with these exact keys:
            {
                "species": "Dog" or "Cat",
                "breed": "Breed Name",
                "confidence": 95,
                "characteristics": ["trait1", "trait2", "trait3"],
                "grooming": "Grooming info",
                "exercise": "Exercise info",
                "health_precautions": "Health precautions info",
                "description": "Breed description"
            }
            Do not wrap the JSON in markdown code blocks like ```json ... ```. Just return the raw JSON string.
            """
            
            # Use PIL image object
            response = model.generate_content([prompt, image])
            text = response.text.strip()
            
            # Clean response if the model accidentally wrapped it in code blocks
            if text.startswith("```"):
                text = text.replace("```json", "", 1).replace("```", "", 1).strip()
            
            result = json.loads(text)
            return result
        except Exception as e:
            # On API failure, print error and fall back to simulation
            print(f"Gemini API Error: {e}")
            # fall through to simulation
            
    # Simulation / Fallback Mode
    time.sleep(2.0)  # Simulate network latency and processing time
    
    # Check filename to see if we can perform smart mapping
    fn = filename.lower()
    if "golden" in fn or "retriever" in fn:
        species, breed = "Dog", "Golden Retriever"
    elif "french" in fn or "bulldog" in fn or "frenchie" in fn:
        species, breed = "Dog", "French Bulldog"
    elif "shepherd" in fn or "german" in fn:
        species, breed = "Dog", "German Shepherd"
    elif "poodle" in fn:
        species, breed = "Dog", "Poodle"
    elif "siamese" in fn:
        species, breed = "Cat", "Siamese"
    elif "persian" in fn:
        species, breed = "Cat", "Persian"
    elif "coon" in fn or "maine" in fn:
        species, breed = "Cat", "Maine Coon"
    else:
        # Random choice from the mock data
        species = random.choice(["Dog", "Cat"])
        breed = random.choice(list(MOCK_BREED_DATA[species].keys()))
        
    data = MOCK_BREED_DATA[species][breed]
    
    return {
        "species": species,
        "breed": breed,
        "confidence": data["confidence"],
        "characteristics": data["characteristics"],
        "grooming": data["grooming"],
        "exercise": data["exercise"],
        "health_precautions": data["health_precautions"],
        "description": data["description"]
    }
