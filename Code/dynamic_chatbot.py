import os
import sys
import json
import random
import pickle
import re
import numpy as np
import tensorflow as tf
import nltk
from nltk.stem import WordNetLemmatizer
from keras.models import load_model
from datetime import datetime

# Import the dynamic response generator
# (In practice, save the previous artifact as dynamic_responses.py and import it)
# from dynamic_responses import DynamicResponseGenerator

# For this example, I'll include a simplified version inline

class DynamicResponseGenerator:
    """Generate dynamic, contextual responses."""
    
    def __init__(self):
        self.conversation_history = []
        self.user_context = {
            'previous_intents': [],
            'student_type': None,
            'program_interest': None
        }
        
    def generate_response(self, intent, intents_json, user_message=""):
        """Generate dynamic response."""
        self._update_context(intent, user_message)
        
        intent_data = None
        for intent_obj in intents_json['intents']:
            if intent_obj['name'] == intent:
                intent_data = intent_obj
                break
        
        if not intent_data:
            return self._generate_fallback()
        
        # Route to specific generators
        generators = {
            'greeting': self._generate_greeting,
            'program_overview': self._generate_program_overview,
            'salary': self._generate_salary_info,
            'tuition': self._generate_tuition_info,
        }
        
        if intent in generators:
            response = generators[intent](intent_data, user_message)
        else:
            response = self._generate_template_response(intent_data, user_message)
        
        response += self._add_contextual_followup(intent)
        
        if 'links' in intent_data and intent_data['links']:
            response += "\n\n🔗 For more details:"
            for link in intent_data['links']:
                response += f"\n• {link}"
        
        return response
    
    def _update_context(self, intent, message):
        """Update conversation context."""
        self.user_context['previous_intents'].append(intent)
        if len(self.user_context['previous_intents']) > 5:
            self.user_context['previous_intents'].pop(0)
        
        if any(word in message.lower() for word in ['international', 'f1', 'visa']):
            self.user_context['student_type'] = 'international'
    
    def _generate_greeting(self, intent_data, message):
        """Generate time-aware greeting."""
        hour = datetime.now().hour
        time_greeting = "Good morning" if hour < 12 else ("Good afternoon" if hour < 17 else "Good evening")
        
        greetings = [
            f"{time_greeting}! I'm the UC Information Systems assistant. How can I help you today?",
            f"Hello! {time_greeting}! I'm here to answer questions about UC's IS programs.",
        ]
        return random.choice(greetings)
    
    def _generate_program_overview(self, intent_data, message):
        """Generate contextual program overview."""
        responses = [
            "The Information Systems program at UC combines business strategy with technology solutions. Students learn to bridge the gap between IT departments and business operations.",
            "UC's IS program prepares you to become a technology leader. You'll blend technical skills with business acumen, management, and analytics.",
        ]
        
        response = random.choice(responses)
        
        if self.user_context.get('student_type') == 'international':
            response += "\n\n🌍 For international students, our program offers excellent STEM OPT opportunities and strong career support."
        
        return response
    
    def _generate_salary_info(self, intent_data, message):
        """Generate salary info with current year."""
        year = datetime.now().year
        
        responses = [
            f"According to recent data (as of {year}), UC IS graduates typically earn:\n\n💰 Starting: $65,000 - $85,000\n💼 Experienced: $90,000 - $120,000+\n\nSalaries vary by role, location, and specialization.",
            f"UC's IS program has excellent outcomes. Based on {year} data:\n\n💵 Entry-level: $60,000 - $80,000\n💵 Mid-level: $85,000 - $110,000\n💵 Senior: $120,000+"
        ]
        return random.choice(responses)
    
    def _generate_tuition_info(self, intent_data, message):
        """Generate tuition info with current year."""
        year = datetime.now().year
        
        response = f"""Tuition for {year}-{year+1} (approximate):

💵 **Undergraduate (per semester):**
• Ohio Residents: ~$6,000 - $7,000
• Non-residents: ~$13,000 - $15,000

💵 **Graduate MSIS (per semester):**
• Ohio Residents: ~$7,500 - $9,000
• Non-residents: ~$14,000 - $16,000"""
        
        if self.user_context.get('student_type') == 'international':
            response += "\n\n🌍 International tuition rates apply. Merit-based scholarships available for exceptional candidates."
        
        return response
    
    def _generate_template_response(self, intent_data, message):
        """Use template with dynamic elements."""
        responses = intent_data.get('responses', [])
        if not responses:
            return self._generate_fallback()
        
        response = random.choice(responses)
        response = response.replace('{year}', str(datetime.now().year))
        return response
    
    def _add_contextual_followup(self, intent):
        """Add contextual follow-up."""
        if intent in ['greeting', 'goodbye', 'thanks']:
            return ""
        
        followups = {
            'program_overview': [
                "\n\nWould you like to know about admission requirements or career outcomes?",
                "\n\nInterested in our co-op program or specializations?",
            ],
            'salary': [
                "\n\nWant to know which companies hire our graduates?",
            ],
        }
        
        if random.random() < 0.5 and intent in followups:
            return random.choice(followups[intent])
        return ""
    
    def _generate_fallback(self):
        """Generate fallback."""
        return "I'm not sure about that. I specialize in UC's Information Systems program. Could you ask about admissions, courses, or careers?"


# --- Setup UTF-8 environment ---
os.environ["PYTHONIOENCODING"] = "utf-8"
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# --- Initialize NLP tools ---
lemmatizer = WordNetLemmatizer()

# --- Load data and model ---
print("🔄 Loading model and data...")
try:
    with open('intent.json', encoding='utf-8') as file:
        intents = json.load(file)
    
    words = pickle.load(open('words.pkl', 'rb'))
    classes = pickle.load(open('classes.pkl', 'rb'))
    model = load_model('chat_bearcats_model.h5')
    print("✅ Model loaded successfully!\n")
except FileNotFoundError as e:
    print(f"❌ Error: Required file not found - {e}")
    exit(1)

# Initialize dynamic response generator
response_generator = DynamicResponseGenerator()

# --- KEYWORD MAPPING (same as before) ---
KEYWORD_INTENT_MAP = {
    # CPT/OPT/STEM
    'cpt': 'cpt_info',
    'curricular practical training': 'cpt_info',
    'opt': 'opt_info',
    'optional practical training': 'opt_info',
    'stem opt': 'stem_opt',
    'stem': 'stem_opt',
    
    # Co-op and Internships
    'co-op': 'co-op',
    'coop': 'co-op',
    'internship': 'co-op',
    'work experience': 'co-op',
    
    # Financial
    'salary': 'salary',
    'pay': 'salary',
    'earn': 'salary',
    'starting salary': 'salary',
    'tuition': 'tuition',
    'cost': 'tuition',
    'fees': 'tuition',
    'scholarship': 'scholarships',
    'financial aid': 'scholarships',
    'funding': 'scholarships',
    
    # MSIS - More specific mappings (checked first due to multi-word keys)
    'msis requirements': 'msis_requirements',
    'msis requirement': 'msis_requirements',
    'masters requirements': 'msis_requirements',
    'graduate requirements': 'msis_requirements',
    'apply for msis': 'msis_requirements',
    'msis online': 'msis_flexibility',
    'msis part-time': 'msis_flexibility',
    'online msis': 'msis_flexibility',
    'flexible msis': 'msis_flexibility',
    'what is msis': 'program_overview',
    'about msis': 'program_overview',
    'msis program': 'program_overview',
    'tell me about msis': 'program_overview',
    'msis info': 'program_overview',
    'msis': 'program_overview', 
    'masters': 'program_overview',
    'graduate program': 'program_overview',
    
    # PhD
    'phd': 'phd_research',
    'doctoral': 'phd_research',
    'phd research': 'phd_research',
    'research': 'phd_research',
    
    # English Proficiency
    'toefl': 'english_proficiency',
    'ielts': 'english_proficiency',
    'duolingo': 'english_proficiency',
    'english requirement': 'english_proficiency',
    'english proficiency': 'english_proficiency',
    
    # Career and Jobs
    'career': 'career_services',
    'career support': 'career_services',
    'career services': 'career_services',
    'job': 'hiring_companies',
    'companies': 'hiring_companies',
    'employer': 'hiring_companies',
    'hire': 'hiring_companies',
    'work': 'hiring_companies',
    
    # Courses and Curriculum
    'courses': 'core_courses',
    'curriculum': 'core_courses',
    'subjects': 'core_courses',
    'study': 'core_courses',
    'elective courses': 'electives',
    'specialization': 'electives',
    'concentration': 'electives',
    'track': 'electives',
    'focus': 'electives',
    
    # Student Services
    'advisor': 'advising',
    'advising': 'advising',
    'academic advising': 'advising',
    'clubs': 'student_orgs',
    'organizations': 'student_orgs',
    'student life': 'student_orgs',
    'student orgs': 'student_orgs',
    
    # Admissions
    'deadline': 'application_deadline',
    'when to apply': 'application_deadline',
    'due date': 'application_deadline',
    'admission': 'admissions_requirements_undergrad',
    'apply': 'admissions_requirements_undergrad',
    'requirements': 'admissions_requirements_undergrad',
    'entry requirements': 'admissions_requirements_undergrad',
    'how to apply': 'admissions_requirements_undergrad',
    
    # Programs and Degrees
    'degree': 'degrees_offered',
    'degrees': 'degrees_offered',
    'bba': 'degrees_offered',
    'bachelor': 'degrees_offered',
    'undergraduate': 'degrees_offered',
    'program': 'program_overview',
    'information systems': 'program_overview',
    'what is is': 'program_overview',
    'about is': 'program_overview',
    'is vs cs': 'is_vs_cs',
    'cs vs is': 'is_vs_cs',
    'computer science': 'is_vs_cs',
    'difference': 'is_vs_cs',
    'international': 'international_students',
    'international student': 'international_students',
    
    # Greetings and Social
    'hello': 'greeting',
    'hi': 'greeting',
    'hey': 'greeting',
    'goodbye': 'goodbye',
    'bye': 'goodbye',
    'thanks': 'thanks',
    'thank you': 'thanks',
}

def clean_up(sentence):
    """Tokenize and lemmatize."""
    sentence_words = nltk.word_tokenize(sentence)
    return [lemmatizer.lemmatize(word.lower()) for word in sentence_words]

def bag_of_words(sentence):
    """Create bag-of-words."""
    sentence_words = clean_up(sentence)
    sentence_words_set = set(sentence_words)
    return np.array([1 if word in sentence_words_set else 0 for word in words])

def match_keyword_intent(sentence, original_message=""):
    """Match intent based on keywords."""
    sentence_lower = sentence.lower()
    original_lower = original_message.lower()
    
    for keyword, intent in KEYWORD_INTENT_MAP.items():
        if keyword in sentence_lower or keyword in original_lower:
            return intent
    return None

def predict_class(sentence, original_message=""):
    """Predict intent class."""
    keyword_intent = match_keyword_intent(sentence, original_message)
    if keyword_intent:
        return [{'intent': keyword_intent, 'probability': 0.95}]
    
    bow = bag_of_words(sentence)
    res = model.predict(np.array([bow]), verbose=0)[0]
    ERROR_THRESHOLD = 0.20
    results = [[i, r] for i, r in enumerate(res) if r > ERROR_THRESHOLD]
    results.sort(key=lambda x: x[1], reverse=True)
    return [{'intent': classes[r[0]], 'probability': float(r[1])} for r in results]

def get_dynamic_response(intents_list, intents_json, user_message):
    """Get dynamic response using generator."""
    if not intents_list:
        return response_generator._generate_fallback()
    
    tag = intents_list[0]['intent']
    probability = intents_list[0]['probability']
    
    if tag == 'fallback' or probability < 0.3:
        return response_generator._generate_fallback()
    
    return response_generator.generate_response(tag, intents_json, user_message)

def fix_uc_references(text):
    """Fix UC references."""
    text = re.sub(r'\bUC\b', 'University of Cincinnati', text)
    text = re.sub(r'\bUC\'s\b', "University of Cincinnati's", text)
    return text

# --- Chatbot loop ---
def run_chatbot():
    """Run the dynamic chatbot."""
    print("🤖 Dynamic Bot is running... (type 'quit' to exit)")
    print("Bot: Hello! How can I help you today? 👋\n")

    while True:
        try:
            message = input("You: ").strip()
            
            if not message:
                continue
                
            if message.lower() in ['quit', 'exit', 'bye', 'goodbye']:
                print("Bot: Goodbye! Have a great day! 👋")
                break

            # Predict intent
            intents_list = predict_class(message)
            
            # Generate dynamic response
            response = get_dynamic_response(intents_list, intents, message)
            response = fix_uc_references(response)
            
            print(f"Bot: {response}\n")

        except KeyboardInterrupt:
            print("\n\nBot: Goodbye! Have a great day! 👋")
            break
        except Exception as e:
            print("Bot: Sorry, something went wrong. Please try again.\n")
            print(f"[Debug] Error: {e}\n")

# --- Main execution ---
if __name__ == "__main__":
    print("\n" + "="*50)
    print("  UC DYNAMIC CHATBOT")
    print("="*50 + "\n")
    run_chatbot()