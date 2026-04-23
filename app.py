from flask import Flask, render_template, request, jsonify, send_from_directory
import json
import os
from datetime import datetime

app = Flask(__name__, 
           static_folder='static',
           static_url_path='/static',
           template_folder='templates')

# Load all data files
def load_data_files():
    """Load all JSON data files"""
    data = {
        'policies': [],
        'surveys': [],
        'training': [],
        'benefits': []
    }
    
    for filename in data.keys():
        filepath = f'data/{filename}.json'
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data[filename] = json.load(f)
            except Exception as e:
                print(f"Error loading {filename}: {e}")
    
    return data

DATA_CACHE = load_data_files()

# Simple keyword matching for queries
def get_response(user_query):
    query = user_query.lower()
    
    # PTO / Leave requests
    if any(word in query for word in ['pto', 'vacation', 'leave', 'time off', 'holiday']):
        return """📅 **Time Off & Leave Policy**

**PTO Accrual:** 15 days per year (1.25 days/month)
**Sick Leave:** 5 additional days annually
**Bereavement:** 3-5 days depending on relation
**Parental Leave:** 12 weeks paid

📝 **To Request Time Off:**
1. Check your balance in HR portal
2. Get manager approval
3. Submit at least 2 weeks in advance

Need help with a specific leave request?"""

    # Remote work
    if any(word in query for word in ['remote', 'wfh', 'work from home', 'hybrid']):
        return """🏠 **Remote Work Policy**

**Standard Policy:** 2 days remote per week
**Full Remote:** Available with manager approval (must be within state)
**Home Office Stipend:** $500 for equipment
**Core Hours:** 10 AM - 3 PM (flexible outside)

✅ **Eligibility:** After 90 days of employment
📧 **To Request:** Email manager with justification

Would you like to submit a remote work request?"""

    # Benefits
    if any(word in query for word in ['benefit', 'insurance', 'health', 'dental', '401k', 'vision']):
        return """💰 **Employee Benefits Package**

**Health Insurance** 🏥
• Medical: 80% company-paid (3 plan options)
• Dental & Vision: 100% company-paid
• HSA/FSA accounts available

**Financial** 💵
• 401(k): 100% match on first 5%
• Life Insurance: 2x annual salary
• Tuition Reimbursement: $5,000/year

**Wellness** 🧘
• Gym membership: $50/month reimbursement
• Mental health: 8 free therapy sessions
• Wellness stipend: $500/year

Open enrollment: November 1-15

Ask about specific benefits for more details!"""

    # Training
    if any(word in query for word in ['training', 'course', 'learn', 'skill', 'workshop']):
        return """🎓 **Available Training Programs**

**Leadership Track** 👔
• Emerging Leaders (4 weeks)
• Executive Presence (2 days)
• Team Management (3 weeks)

**Technical Skills** 💻
• Python for Beginners
• Data Analytics Certification
• Project Management (PMP prep)

**Soft Skills** 🤝
• Communication Excellence
• Conflict Resolution
• Time Management

📅 **Next Sessions:** Starting every Monday
💰 **Cost:** Free for employees
🎯 **Register:** Reply with course name

Which training interests you?"""

    # Company Culture
    if any(word in query for word in ['culture', 'values', 'mission', 'vision']):
        return """🌟 **Our Company Culture**

**Core Values:**
✨ Innovation First - Encourage new ideas
🤝 Team Over Self - Support each other
🎯 Customer Obsessed - Always deliver value
📈 Grow Together - Learn & develop daily

**What Employees Say:**
"Best place I've worked!" ⭐⭐⭐⭐⭐
"Great work-life balance" ⭐⭐⭐⭐
"Supportive management" ⭐⭐⭐⭐⭐

**Current Engagement Score:** 87% 👍

Want to share feedback about our culture?"""

    # Recognition
    if any(word in query for word in ['kudos', 'recognize', 'appreciate', 'shout out']):
        return """🎉 **Peer Recognition Program**

**How to Recognize:**
1. Reply with: "Recognize [Name] for [achievement]"
2. I'll make sure they get kudos
3. Recognition is shared in monthly newsletter

**Recognition Categories:**
🏆 Excellence Award - Outstanding work
🤝 Team Player - Great collaboration
💡 Innovation Star - Creative solution
🎯 Customer Hero - Exceptional service

**Rewards:** Recognized employees get:
• Points for gift cards ($25-100)
• Shout-out in company meeting
• Entry into quarterly raffle

Who would you like to recognize today?"""

    # Engagement Survey
    if any(word in query for word in ['survey', 'feedback', 'engagement', 'poll']):
        return """📊 **Employee Engagement Survey**

**Latest Results (Q1 2024):**
• Overall satisfaction: 4.2/5 ⭐
• Recommend to friend: 89% ✅
• Work-life balance: 4.5/5 🌟
• Growth opportunities: 3.8/5 📈

**Key Themes:**
✅ Strong team collaboration
✅ Great leadership support
🔄 Improving communication
📚 More training requested

**Next Survey:** Opens May 1st

Would you like to take a quick pulse check?"""

    # Wellness/Mental Health
    if any(word in query for word in ['wellness', 'stress', 'mental', 'burnout', 'feeling']):
        return """💚 **Wellness & Mental Health Support**

**Available Resources:**
🧘 **Meditation** - Daily 10-min guided sessions
💬 **Counseling** - 24/7 confidential hotline
📚 **Resources** - Stress management library
🏥 **Mental Health Days** - 3 wellness days/year

**Quick Tips for Today:**
• Take a 5-min breathing break
• Step away from screen every hour
• Talk to a colleague or friend
• Use your wellness stipend

**EAP Hotline:** 1-800-555-1234 (24/7)

Need to talk? I'm here to listen. 💙"""

    # HR Policies
    if any(word in query for word in ['policy', 'hr', 'conduct', 'code', 'ethics']):
        policies = DATA_CACHE.get('policies', [])
        if policies:
            response = "📜 **Company Policies** 📜\n\n"
            for policy in policies[:3]:
                response += f"**{policy.get('title', 'Policy')}**\n"
                response += f"{policy.get('content', '')[:200]}...\n\n"
            return response
        return """📜 **Key HR Policies**

**Code of Conduct:** Professional behavior, respect, integrity
**Attendance Policy:** Report absences by 9 AM
**Dress Code:** Business casual (Remote: comfortable)
**Data Security:** Protect company information

For full policy manual, visit HR portal or ask specific questions."""

    # Greeting
    if any(word in query for word in ['hello', 'hi', 'hey', 'greetings']):
        return """👋 **Hello! I'm your HR Assistant** 

I'm here to help with:
📅 **Time Off** - PTO, leave policies
🏠 **Remote Work** - Hybrid schedules
💰 **Benefits** - Insurance, 401k, wellness
🎓 **Training** - Courses & development
🎉 **Recognition** - Send kudos to teammates
💚 **Wellness** - Mental health resources
📊 **Surveys** - Engagement results

**Try asking:**
• "How much PTO do I have?"
• "Remote work policy"
• "Tell me about benefits"
• "Available training"

How can I help you today? 🚀"""

    # Default response
    return """🤔 **I can help with HR questions!**

Try asking about:
• 📅 **PTO & Leave** - "Vacation policy"
• 🏠 **Remote Work** - "WFH guidelines"
• 💰 **Benefits** - "Health insurance"
• 🎓 **Training** - "Leadership courses"
• 🎉 **Recognition** - "Send kudos"
• 💚 **Wellness** - "Stress management"

What would you like to know? 💡"""

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message', '').strip()
    
    if not user_message:
        return jsonify({'error': 'Please enter a message'})
    
    response = get_response(user_message)
    return jsonify({'response': response})

@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚀 Employee Engagement Assistant")
    print("="*50)
    print(f"\n✨ Click here: http://127.0.0.1:5000")
    print("\n💡 Features: HR Policies, Benefits, Training, Recognition, Wellness")
    print("="*50 + "\n")
    
    app.run(debug=False, host='127.0.0.1', port=5000)