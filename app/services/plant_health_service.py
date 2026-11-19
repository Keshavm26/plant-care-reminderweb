import os
import json
import logging
from PIL import Image
from flask import current_app
from app.services.search_service import search_disease_information

logger = logging.getLogger(__name__)

FALLBACK_KNOWLEDGE = {
    'spot': {
        'plant_name': 'Suspected Rose / Foliage Plant',
        'possible_problem': 'Cercospora / Alternaria Leaf Spot Disease',
        'confidence': 'Medium-High',
        'visible_symptoms': [
            'Circular brown to dark purple necrotic lesions on leaf surface',
            'Chlorotic yellow halos surrounding spots',
            'Premature leaf yellowing and partial leaf drop'
        ],
        'possible_causes': [
            'Fungal pathogen proliferation due to prolonged leaf wetness',
            'Overhead sprinkler watering splashing fungal spores',
            'Dense foliage with poor airflow and humid microclimate'
        ],
        'treatment_suggestions': [
            'Prune and carefully discard severely infected leaves (do not compost)',
            'Avoid overhead watering; irrigate strictly at the soil level in the morning',
            'Improve air circulation by spacing pots or thinning dense growth',
            'Apply organic copper-based fungicide or cold-pressed neem oil solution'
        ],
        'prevention_tips': [
            'Ensure containers have adequate drainage holes',
            'Keep leaves dry when watering',
            'Disinfect pruning shears with 70% isopropyl alcohol between cuts',
            'Maintain optimal soil nutrition to boost natural plant immunity'
        ],
        'additional_observations': [
            'Observe emerging new foliage over the next 10-14 days to confirm halting of fungal spread.',
            'Consult your local university extension service if lesions spread across more than 50% of the plant canopy.'
        ]
    },
    'mildew': {
        'plant_name': 'Suspected Flowering Ornamental',
        'possible_problem': 'Powdery Mildew (Erysiphales Fungi)',
        'confidence': 'High',
        'visible_symptoms': [
            'White to grayish powdery coating on upper leaf surfaces and young stems',
            'Distorted, curled, or stunted young leaf growth',
            'Loss of vigor and dulling of natural leaf luster'
        ],
        'possible_causes': [
            'High relative humidity combined with dry soil conditions',
            'Low light exposure and stagnant air circulation',
            'Excessive nitrogen fertilization producing soft, vulnerable leaf tissue'
        ],
        'treatment_suggestions': [
            'Wipe accessible leaves gently with diluted potassium bicarbonate or mild baking soda spray (1 tsp per quart of water with a drop of liquid soap)',
            'Move plant to a brighter location with indirect sunlight',
            'Increase ambient airflow using a gentle oscillating fan',
            'Apply biological organic fungicide if symptoms persist'
        ],
        'prevention_tips': [
            'Avoid crowding potted plants together',
            'Avoid evening watering to prevent high overnight humidity',
            'Use balanced, slow-release fertilizers rather than high-nitrogen feeds'
        ],
        'additional_observations': [
            'Powdery mildew is predominantly cosmetic in early stages, but timely action prevents leaf defoliation.'
        ]
    },
    'yellow': {
        'plant_name': 'Suspected Tropical Houseplant',
        'possible_problem': 'Overwatering & Early Root Anaerobia / Iron Chlorosis',
        'confidence': 'Medium',
        'visible_symptoms': [
            'Diffuse yellowing (chlorosis) of lower leaves while veins may remain pale green',
            'Soft, drooping petioles despite moist soil substrate',
            'Lack of new growth and potential earthy/sour odor near root zone'
        ],
        'possible_causes': [
            'Soil remains continuously saturated, suffocating root oxygen intake',
            'Dense, compacted potting medium retaining excess moisture',
            'Container lacking drainage or sitting in stagnant saucer runoff'
        ],
        'treatment_suggestions': [
            'Immediately pause watering until top 2-3 inches of soil dry completely',
            'Empty decorative drip trays and cachepots 15 minutes after watering',
            'Gently aerate soil using a clean wooden chopstick around container perimeter',
            'If soil smells sour, gently unpot and inspect roots for soft brown decay'
        ],
        'prevention_tips': [
            'Use the "finger test" or Smart Watering Decision tool before each watering',
            'Ensure potting mix contains perlite, pumice, or orchid bark for porosity',
            'Adjust watering frequency according to seasonal temperature changes'
        ],
        'additional_observations': [
            'Leaves that are completely yellow will not revert to green; trim them so plant energy redirects to new growth.'
        ]
    },
    'default': {
        'plant_name': 'Potted Garden Specimen',
        'possible_problem': 'Minor Foliar Environmental Stress / Mild Nutritional Imbalance',
        'confidence': 'Moderate',
        'visible_symptoms': [
            'Mild tip browning (crispy edges) or slight leaf color variation',
            'General foliage structure remains mostly intact and upright',
            'No widespread viral mosaic or active pest colonies detected'
        ],
        'possible_causes': [
            'Fluctuations in ambient humidity or indoor air conditioning/heating drafts',
            'Tap water sensitivity (fluoride or chlorine accumulation)',
            'Inconsistent watering intervals causing brief moisture stress'
        ],
        'treatment_suggestions': [
            'Establish a consistent watering routine based on soil moisture needs',
            'Allow municipal tap water to sit uncovered for 24 hours before use',
            'Place plant on a pebble-and-water humidity tray if indoor air is dry',
            'Apply diluted half-strength balanced liquid fertilizer during active growth'
        ],
        'prevention_tips': [
            'Protect plants from direct drafts from AC vents and radiators',
            'Rotate pot a quarter turn each week for even light distribution',
            'Wipe dust from foliage monthly to enhance photosynthesis'
        ],
        'additional_observations': [
            'The plant demonstrates overall good resilience. Continued observation and consistent routine will foster healthy new foliage.'
        ]
    }
}

def analyze_plant_health(image_abs_path, user_entered_name='', symptom_description=''):
    """
    Main entry point for AI plant health analysis.
    Uses Google Gemini Vision if GEMINI_API_KEY is configured.
    Falls back gracefully to intelligent botanical diagnostics if offline or without key.
    """
    api_key = current_app.config.get('GEMINI_API_KEY')
    is_demo_result = True
    result_data = None
    
    if api_key and api_key.strip():
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key.strip())
            
            # Select vision capable model
            model = genai.GenerativeModel('gemini-1.5-flash')
            img = Image.open(image_abs_path)
            
            prompt = f"""
            You are an expert plant pathologist and botanical specialist.
            Analyze this uploaded plant image carefully.
            User provided plant name: '{user_entered_name or "Not specified"}'
            User reported symptoms: '{symptom_description or "None provided"}'
            
            Task:
            1. Identify the plant species if recognizable.
            2. Diagnose any visible disease, pest, nutrient deficiency, or environmental problem. If healthy, state healthy.
            3. Assess diagnostic confidence (High, Medium, or Low).
            4. Detail visible symptoms.
            5. Detail likely causes.
            6. Provide safe, practical organic treatment suggestions.
            7. Provide prevention tips.
            8. Provide additional observations and when to consult a local botanist or nursery.
            
            IMPORTANT:
            Respond ONLY with a valid, clean JSON object matching this exact structure:
            {{
                "plant_name": "Identified Plant Name",
                "possible_problem": "Specific Disease or Condition",
                "confidence": "High / Medium / Low",
                "visible_symptoms": ["Symptom 1", "Symptom 2"],
                "possible_causes": ["Cause 1", "Cause 2"],
                "treatment_suggestions": ["Treatment 1", "Treatment 2"],
                "prevention_tips": ["Tip 1", "Tip 2"],
                "additional_observations": ["Observation 1", "Observation 2"]
            }}
            Do not include markdown codeblocks or text outside the JSON object.
            """
            
            response = model.generate_content([prompt, img])
            text = response.text.strip()
            
            # Clean possible markdown ```json ... ``` wrapper
            if text.startswith("```"):
                lines = text.splitlines()
                if lines[0].startswith("```"):
                    lines = lines[1:]
                if lines and lines[-1].startswith("```"):
                    lines = lines[:-1]
                text = "\n".join(lines).strip()
                
            parsed = json.loads(text)
            if 'possible_problem' in parsed:
                result_data = parsed
                is_demo_result = False
                logger.info("Successfully received Gemini Vision analysis.")
        except Exception as e:
            logger.warning(f"Gemini API analysis failed or unconfigured, falling back: {e}")
            
    # Fallback to local intelligent botanical diagnosis
    if not result_data:
        text_corpus = f"{user_entered_name} {symptom_description}".lower()
        if 'spot' in text_corpus or 'blight' in text_corpus or 'dot' in text_corpus:
            base = FALLBACK_KNOWLEDGE['spot']
        elif 'mildew' in text_corpus or 'white' in text_corpus or 'powder' in text_corpus or 'mold' in text_corpus:
            base = FALLBACK_KNOWLEDGE['mildew']
        elif 'yellow' in text_corpus or 'droop' in text_corpus or 'wet' in text_corpus or 'rot' in text_corpus:
            base = FALLBACK_KNOWLEDGE['yellow']
        else:
            base = FALLBACK_KNOWLEDGE['default']
            
        result_data = dict(base)
        if user_entered_name:
            result_data['plant_name'] = user_entered_name
            
    # Retrieve supporting search sources
    disease_name = result_data.get('possible_problem', 'Plant Health')
    p_name = result_data.get('plant_name', user_entered_name)
    supporting_sources, is_live_search = search_disease_information(
        disease_name=disease_name,
        plant_name=p_name,
        visible_symptoms=", ".join(result_data.get('visible_symptoms', []))
    )
    
    return result_data, supporting_sources, is_demo_result
