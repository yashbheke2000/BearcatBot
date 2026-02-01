import random
import re
from datetime import datetime

class DynamicResponseGenerator:
    """Generate dynamic, contextual responses instead of static ones."""
    
    def __init__(self):
        self.conversation_history = []
        self.user_context = {
            'name': None,
            'program_interest': None,
            'student_type': None,  # undergraduate, graduate, international
            'previous_intents': []
        }
        
    def generate_response(self, intent, intents_json, user_message=""):
        """Generate a dynamic response based on intent and context."""
        
        # Update context
        self._update_context(intent, user_message)
        
        # Find the intent in JSON
        intent_data = None
        for intent_obj in intents_json['intents']:
            if intent_obj['name'] == intent:
                intent_data = intent_obj
                break
        
        if not intent_data:
            return self._generate_fallback()
        
        # Generate dynamic response based on intent type
        response_generators = {
            'greeting': self._generate_greeting,
            'program_overview': self._generate_program_overview,
            'msis_requirements': self._generate_msis_requirements,
            'salary': self._generate_salary_info,
            'tuition': self._generate_tuition_info,
            'cpt_info': self._generate_cpt_info,
            'opt_info': self._generate_opt_info,
            'career_services': self._generate_career_services,
            'hiring_companies': self._generate_hiring_companies,
            'core_courses': self._generate_courses_info,
        }
        
        # Use custom generator if available, otherwise use template-based
        if intent in response_generators:
            response = response_generators[intent](intent_data, user_message)
        else:
            response = self._generate_template_response(intent_data, user_message)
        
        # Add contextual follow-up
        response += self._add_contextual_followup(intent)
        
        # Add links if available
        if 'links' in intent_data and intent_data['links']:
            response += "\n\n🔗 For more details:"
            for link in intent_data['links']:
                response += f"\n• {link}"
        
        return response
    
    def _update_context(self, intent, message):
        """Update conversation context."""
        self.user_context['previous_intents'].append(intent)
        
        # Keep only last 5 intents
        if len(self.user_context['previous_intents']) > 5:
            self.user_context['previous_intents'].pop(0)
        
        # Detect student type
        if any(word in message.lower() for word in ['international', 'f1', 'visa', 'toefl', 'ielts']):
            self.user_context['student_type'] = 'international'
        elif any(word in message.lower() for word in ['graduate', 'masters', 'msis', 'phd']):
            self.user_context['program_interest'] = 'graduate'
        elif any(word in message.lower() for word in ['undergraduate', 'bachelor', 'bba']):
            self.user_context['program_interest'] = 'undergraduate'
    
    def _generate_greeting(self, intent_data, message):
        """Generate personalized greeting."""
        time_hour = datetime.now().hour
        
        if time_hour < 12:
            time_greeting = "Good morning"
        elif time_hour < 17:
            time_greeting = "Good afternoon"
        else:
            time_greeting = "Good evening"
        
        greetings = [
            f"{time_greeting}! I'm the UC Information Systems assistant. How can I help you today?",
            f"Hello! {time_greeting}! I'm here to answer your questions about UC's IS programs.",
            f"{time_greeting}! Ready to learn about Information Systems at University of Cincinnati?",
        ]
        
        # Personalize for returning conversation
        if len(self.user_context['previous_intents']) > 3:
            return f"Welcome back! What else would you like to know about UC's IS program?"
        
        return random.choice(greetings)
    
    def _generate_program_overview(self, intent_data, message):
        """Generate dynamic program overview."""
        base_responses = [
            "The Information Systems program at UC combines business strategy with technology solutions. Students learn to bridge the gap between IT departments and business operations.",
            "UC's IS program is unique—it focuses on using technology to solve real business problems. You'll work on projects with actual companies and gain hands-on experience.",
            "Information Systems at UC prepares you to become a technology leader in business. The program blends technical skills with business acumen, management, and analytics.",
        ]
        
        response = random.choice(base_responses)
        
        # Add context-specific information
        if self.user_context.get('student_type') == 'international':
            response += "\n\nFor international students, our program offers excellent STEM OPT opportunities and strong career support with CPT/OPT guidance."
        
        if 'msis' in message.lower() or self.user_context.get('program_interest') == 'graduate':
            response += "\n\nOur MSIS program offers flexible online and part-time options, perfect for working professionals."
        
        return response
    
    def _generate_msis_requirements(self, intent_data, message):
        """Generate dynamic MSIS requirements info."""
        base_info = """The MSIS program requirements typically include:

📋 **Academic Background:**
• Bachelor's degree from an accredited institution
• Minimum 3.0 GPA (competitive applicants often have 3.3+)
• No specific undergraduate major required—we welcome diverse backgrounds!

📝 **Application Materials:**
• Online application with personal statement
• Official transcripts
• Resume highlighting relevant experience
• Letters of recommendation (usually 2-3)"""
        
        # Add context for international students
        if self.user_context.get('student_type') == 'international':
            base_info += "\n\n🌍 **For International Students:**\n• TOEFL (minimum 80) or IELTS (minimum 6.5) or Duolingo (minimum 110)\n• Credential evaluation if degree is from outside the US\n• Proof of financial support"
        
        # Check if they asked about specific tests
        if any(test in message.lower() for test in ['gre', 'gmat']):
            base_info += "\n\n💡 The GRE/GMAT is typically **not required** for the MSIS program, though strong scores can strengthen your application."
        
        return base_info
    
    def _generate_salary_info(self, intent_data, message):
        """Generate dynamic salary information."""
        year = datetime.now().year
        
        responses = [
            f"According to recent data (as of {year}), UC IS graduates typically earn competitive starting salaries:\n\n💰 **Average Starting Salary:** $65,000 - $85,000\n💼 **Experienced Professionals:** $90,000 - $120,000+\n\nSalaries vary based on role, location, and specialization. Positions in data analytics, cybersecurity, and IT consulting tend to be on the higher end.",
            
            f"UC's IS program has excellent career outcomes. Based on {year} data:\n\n💵 **Entry-level positions:** $60,000 - $80,000\n💵 **Mid-level (3-5 years):** $85,000 - $110,000\n💵 **Senior roles:** $120,000+\n\nMany graduates receive multiple job offers before graduation through our co-op program and career services.",
        ]
        
        response = random.choice(responses)
        
        # Add location context if mentioned
        if any(city in message.lower() for city in ['cincinnati', 'ohio', 'midwest']):
            response += "\n\n📍 In the Cincinnati/Ohio region, salaries are very competitive with a lower cost of living compared to coastal tech hubs."
        
        return response
    
    def _generate_tuition_info(self, intent_data, message):
        """Generate dynamic tuition information."""
        year = datetime.now().year
        
        base_response = f"""Tuition for the {year}-{year+1} academic year (rates are approximate and subject to change):

💵 **Undergraduate (per semester):**
• Ohio Residents: ~$6,000 - $7,000
• Non-residents: ~$13,000 - $15,000

💵 **Graduate MSIS (per semester):**
• Ohio Residents: ~$7,500 - $9,000
• Non-residents: ~$14,000 - $16,000

📚 Additional costs include books, fees, and living expenses."""
        
        # Add scholarship info if relevant
        if 'scholarship' in message.lower() or 'financial aid' in message.lower():
            base_response += "\n\n💰 **Financial Aid:**\nMany students receive scholarships, assistantships, or financial aid. I recommend checking with the financial aid office for specific opportunities!"
        
        if self.user_context.get('student_type') == 'international':
            base_response += "\n\n🌍 **International Students:**\nInternational tuition rates apply. Some merit-based scholarships are available for exceptional candidates."
        
        return base_response
    
    def _generate_cpt_info(self, intent_data, message):
        """Generate dynamic CPT information."""
        response = """**Curricular Practical Training (CPT)** is work authorization for international students:

✅ **What it is:**
CPT allows F-1 students to work off-campus in positions directly related to their major during their program.

📋 **Requirements:**
• Must be enrolled full-time for at least one academic year
• Employment must be integral to your curriculum (like co-op)
• Requires authorization from International Services before starting

⏰ **Duration:**
• Part-time CPT: Up to 20 hrs/week while classes are in session
• Full-time CPT: Available during breaks and for co-op terms

💼 UC's IS program is excellent for CPT because co-op and internships are built into the curriculum!"""
        
        # Add related info if they might be confused
        if 'opt' in message.lower():
            response += "\n\n💡 **CPT vs OPT:** CPT is used *during* your studies (like co-op), while OPT is used *after* graduation for up to 12 months (36 for STEM)."
        
        return response
    
    def _generate_opt_info(self, intent_data, message):
        """Generate dynamic OPT information."""
        response = """**Optional Practical Training (OPT)** provides work authorization after graduation:

🎓 **Standard OPT:**
• 12 months of work authorization
• Must be in a role related to your field of study
• Apply 90 days before to 60 days after graduation

🔬 **STEM OPT Extension:**
UC's Information Systems programs qualify for the 24-month STEM extension!

⭐ **Total Benefit:** Up to 36 months of work authorization (12 + 24)

📋 **Requirements for STEM Extension:**
• Employed by E-Verify company
• Complete I-983 training plans with employer
• Report to USCIS every 6 months"""
        
        if 'stem' in message.lower():
            response += "\n\n✅ **Yes! UC's IS programs are STEM-designated**, which qualifies you for the extended OPT period."
        
        return response
    
    def _generate_career_services(self, intent_data, message):
        """Generate dynamic career services info."""
        responses = [
            """UC's Lindner College offers comprehensive career support:

🎯 **Career Services Include:**
• One-on-one career counseling and resume reviews
• Mock interviews and networking workshops
• Career fairs with 100+ employers
• Job board with exclusive postings
• LinkedIn profile optimization
• Salary negotiation coaching

📈 **Strong Outcomes:** 90%+ of IS graduates receive job offers within 6 months of graduation.""",

            """Career support at UC goes beyond the basics:

💼 **What We Offer:**
• Dedicated IS career advisor who knows the industry
• Direct connections to hiring companies (Amazon, GE, P&G, Fifth Third Bank)
• Co-op program that becomes full-time job pipeline
• Alumni mentorship network
• Professional development workshops

🤝 Many students get hired by their co-op employers after graduation!"""
        ]
        
        return random.choice(responses)
    
    def _generate_hiring_companies(self, intent_data, message):
        """Generate dynamic hiring companies info."""
        companies = [
            ["Amazon", "GE", "Procter & Gamble", "Fifth Third Bank", "Kroger"],
            ["84.51°", "Macy's Technology", "Western & Southern", "Cincinnati Children's Hospital", "UC Health"],
            ["Worldpay/FIS", "Fortech", "Great American Insurance", "Paycor", "Cardinal Health"]
        ]
        
        selected = random.choice(companies)
        
        response = f"""UC IS graduates are hired by leading companies across industries:

🏢 **Top Employers Include:**
{chr(10).join(f'• {company}' for company in selected)}

💼 **Industries:**
Technology, Finance, Healthcare, Retail, Consulting, Manufacturing

🌟 **Local Advantage:** Cincinnati is home to numerous Fortune 500 headquarters, providing excellent opportunities."""
        
        if 'international' in message.lower() or self.user_context.get('student_type') == 'international':
            response += "\n\n🌍 Many of these companies sponsor H-1B visas for international graduates, especially in data analytics and cybersecurity roles."
        
        return response
    
    def _generate_courses_info(self, intent_data, message):
        """Generate dynamic course information."""
        response = """UC's IS curriculum includes both technical and business courses:

📊 **Core Areas:**
• **Data & Analytics:** Database Management, Business Intelligence, Data Mining
• **Systems Development:** Application Development, Systems Analysis & Design
• **Technology Management:** IT Strategy, Project Management
• **Cybersecurity:** Information Security, Risk Management
• **Business Integration:** Business Process Management, ERP Systems

💡 The curriculum is regularly updated based on industry needs and emerging technologies."""
        
        if 'project' in message.lower() or 'hands-on' in message.lower():
            response += "\n\n🛠️ **Hands-On Learning:** Every course includes real-world projects. You'll build applications, analyze datasets, and solve business problems."
        
        return response
    
    def _generate_template_response(self, intent_data, message):
        """Generate response using templates for other intents."""
        responses = intent_data.get('responses', [])
        if not responses:
            return self._generate_fallback()
        
        base_response = random.choice(responses)
        
        # Add dynamic elements
        base_response = base_response.replace('{year}', str(datetime.now().year))
        
        return base_response
    
    def _add_contextual_followup(self, intent):
        """Add contextual follow-up questions."""
        # Don't add follow-ups for greetings and goodbyes
        if intent in ['greeting', 'goodbye', 'thanks']:
            return ""
        
        # Check conversation flow
        previous = self.user_context['previous_intents']
        
        followups = {
            'program_overview': [
                "\n\nWould you like to know about admission requirements or career outcomes?",
                "\n\nInterested in learning about our co-op program or specializations?",
            ],
            'msis_requirements': [
                "\n\nShould I explain the application process or timeline?",
                "\n\nWould you like information about scholarships or career support?",
            ],
            'salary': [
                "\n\nWant to know which companies hire our graduates?",
                "\n\nInterested in our career services or co-op opportunities?",
            ],
            'cpt_info': [
                "\n\nWould you also like to know about OPT and STEM extensions?",
            ],
            'opt_info': [
                "\n\nInterested in companies that sponsor work visas?",
            ],
        }
        
        # Only add follow-up occasionally to avoid being repetitive
        if random.random() < 0.6 and intent in followups:
            return random.choice(followups[intent])
        
        return ""
    
    def _generate_fallback(self):
        """Generate fallback response."""
        fallbacks = [
            "I'm not quite sure about that specific question. I specialize in UC's Information Systems program. Could you ask about admissions, courses, careers, or student life?",
            "That's outside my expertise area. I focus on UC's IS program—would you like to know about program requirements, career outcomes, or student experiences?",
            "I don't have information on that topic, but I can tell you all about UC's Information Systems program! What aspect interests you—academics, careers, or student life?",
        ]
        return random.choice(fallbacks)


# Integration with existing chatbot
def get_dynamic_response(intents_list, intents_json, user_message, generator):
    """Enhanced version of get_response using dynamic generation."""
    if not intents_list:
        return generator._generate_fallback()
    
    tag = intents_list[0]['intent']
    probability = intents_list[0]['probability']
    
    if tag == 'fallback':
        return generator._generate_fallback()
    
    threshold = 0.3 if probability < 0.9 else 0.0
    if probability < threshold:
        return "I'm not fully confident about that. Could you rephrase your question about UC's Information Systems program?"
    
    return generator.generate_response(tag, intents_json, user_message)