from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import json
import re
import os
from collections import Counter
from math import sqrt
import pypdf
import io

app = Flask(__name__)
CORS(app)

# Mock internship dataset
INTERNSHIPS_DATA = [
    {
        "id": 1,
        "title": "Digital Marketing Intern",
        "company": "TechCorp India",
        "sector": "Technology",
        "skills_required": ["digital marketing", "social media", "content writing", "analytics"],
        "location": "Delhi",
        "description": "Learn digital marketing strategies for tech products",
        "duration": "3 months",
        "stipend": "₹15,000/month"
    },
    {
        "id": 2,
        "title": "Finance Analyst Intern",
        "company": "HDFC Bank",
        "sector": "Banking & Finance",
        "skills_required": ["accounting", "excel", "financial analysis", "data analysis"],
        "location": "Mumbai",
        "description": "Assist in financial planning and analysis",
        "duration": "6 months",
        "stipend": "₹20,000/month"
    },
    {
        "id": 3,
        "title": "Software Development Intern",
        "company": "Infosys",
        "sector": "IT Services",
        "skills_required": ["python", "web development", "database", "programming"],
        "location": "Bangalore",
        "description": "Develop web applications and learn software engineering",
        "duration": "4 months",
        "stipend": "₹25,000/month"
    },
    {
        "id": 4,
        "title": "Content Writing Intern",
        "company": "Media Plus",
        "sector": "Media & Communications",
        "skills_required": ["writing", "research", "creativity", "communication"],
        "location": "Delhi",
        "description": "Create engaging content for digital platforms",
        "duration": "3 months",
        "stipend": "₹12,000/month"
    },
    {
        "id": 5,
        "title": "HR Assistant Intern",
        "company": "Tata Consultancy",
        "sector": "Human Resources",
        "skills_required": ["communication", "organization", "ms office", "recruitment"],
        "location": "Chennai",
        "description": "Support recruitment and employee engagement activities",
        "duration": "3 months",
        "stipend": "₹18,000/month"
    },
    {
        "id": 6,
        "title": "Data Science Intern",
        "company": "Analytics Pro",
        "sector": "Technology",
        "skills_required": ["python", "data analysis", "machine learning", "statistics"],
        "location": "Hyderabad",
        "description": "Work on data science projects and learn ML techniques",
        "duration": "6 months",
        "stipend": "₹22,000/month"
    },
    {
        "id": 7,
        "title": "Mechanical Engineering Intern",
        "company": "Mahindra & Mahindra",
        "sector": "Manufacturing",
        "skills_required": ["cad", "design", "manufacturing", "quality control"],
        "location": "Pune",
        "description": "Support product design and manufacturing processes",
        "duration": "4 months",
        "stipend": "₹16,000/month"
    },
    {
        "id": 8,
        "title": "Sales & Marketing Intern",
        "company": "Asian Paints",
        "sector": "Sales & Marketing",
        "skills_required": ["sales", "customer service", "presentation", "market research"],
        "location": "Kolkata",
        "description": "Learn sales strategies and market analysis",
        "duration": "3 months",
        "stipend": "₹14,000/month"
    },
    {
        "id": 9,
        "title": "Graphic Design Intern",
        "company": "Creative Studio",
        "sector": "Design & Creative",
        "skills_required": ["photoshop", "illustrator", "creativity", "design thinking"],
        "location": "Mumbai",
        "description": "Create visual designs for brands and campaigns",
        "duration": "3 months",
        "stipend": "₹13,000/month"
    },
    {
        "id": 10,
        "title": "Research Assistant Intern",
        "company": "ISRO",
        "sector": "Research & Development",
        "skills_required": ["research", "analysis", "documentation", "technical writing"],
        "location": "Bangalore",
        "description": "Support space research and documentation projects",
        "duration": "6 months",
        "stipend": "₹20,000/month"
    },
    {
        "id": 11,
        "title": "Civil Engineering Intern",
        "company": "L&T Construction",
        "sector": "Construction",
        "skills_required": ["autocad", "site management", "surveying", "project planning"],
        "location": "Delhi",
        "description": "Learn construction project management and site operations",
        "duration": "4 months",
        "stipend": "₹17,000/month"
    },
    {
        "id": 12,
        "title": "Business Analyst Intern",
        "company": "Wipro",
        "sector": "Consulting",
        "skills_required": ["business analysis", "problem solving", "excel", "communication"],
        "location": "Noida",
        "description": "Analyze business processes and suggest improvements",
        "duration": "5 months",
        "stipend": "₹19,000/month"
    }
]

def calculate_similarity(candidate_profile, internship):
    """Calculate similarity between candidate and internship using simple keyword matching"""
    
    # Extract candidate information
    candidate_skills = [skill.strip().lower() for skill in candidate_profile.get('skills', '').split(',')]
    candidate_sector = candidate_profile.get('sector', '').lower()
    candidate_location = candidate_profile.get('location', '').lower()
    candidate_education = candidate_profile.get('education', '').lower()
    
    # Extract internship information
    internship_skills = [skill.lower() for skill in internship['skills_required']]
    internship_sector = internship['sector'].lower()
    internship_location = internship['location'].lower()
    
    # Calculate skill match (60% weight)
    skill_matches = len(set(candidate_skills) & set(internship_skills))
    total_skills = len(set(candidate_skills + internship_skills))
    skill_similarity = (skill_matches / max(total_skills, 1)) if total_skills > 0 else 0
    
    # Calculate sector match (25% weight)
    sector_similarity = 1.0 if candidate_sector in internship_sector or internship_sector in candidate_sector else 0.0
    
    # Calculate location match (15% weight)
    location_similarity = 1.0 if candidate_location in internship_location or internship_location in candidate_location else 0.0
    
    # Combined similarity score
    similarity = (skill_similarity * 0.6) + (sector_similarity * 0.25) + (location_similarity * 0.15)
    
    return similarity, skill_matches, len(candidate_skills), len(internship_skills)

def get_recommendation_level(similarity_score):
    """Map similarity score to recommendation level"""
    if similarity_score >= 0.8:
        return {"level": "Best Fit", "icon": "✅", "color": "#2d5f2f", "bg": "#d4edda"}
    elif similarity_score >= 0.6:
        return {"level": "OK", "icon": "🙂", "color": "#495057", "bg": "#d1ecf1"}
    elif similarity_score >= 0.4:
        return {"level": "Wait", "icon": "⏳", "color": "#856404", "bg": "#fff3cd"}
    else:
        return {"level": "Skip", "icon": "❌", "color": "#721c24", "bg": "#f8d7da"}

def generate_explanation(candidate_profile, internship, skill_matches, total_candidate_skills, total_internship_skills):
    """Generate story-style explanation for the recommendation"""
    
    candidate_skills = [skill.strip().lower() for skill in candidate_profile.get('skills', '').split(',')]
    internship_skills = [skill.lower() for skill in internship['skills_required']]
    matched_skills = list(set(candidate_skills) & set(internship_skills))
    
    explanation = f"🎯 **{internship['title']}** at {internship['company']}\n\n"
    
    if matched_skills:
        explanation += f"✅ **Skills Match**: {', '.join(matched_skills[:3]).title()}\n"
    
    if candidate_profile.get('sector', '').lower() in internship['sector'].lower():
        explanation += f"🏢 **Sector Match**: {internship['sector']}\n"
    
    if candidate_profile.get('location', '').lower() in internship['location'].lower():
        explanation += f"📍 **Location Match**: {internship['location']}\n"
    
    explanation += f"⏱️ **Duration**: {internship['duration']}\n"
    explanation += f"💰 **Stipend**: {internship['stipend']}"
    
    return explanation

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/test')
def test():
    return "Flask is working! If you see this, the server is running correctly."

@app.route('/api/recommend', methods=['POST'])
def recommend():
    try:
        candidate_profile = request.json
        
        recommendations = []
        
        for internship in INTERNSHIPS_DATA:
            similarity, skill_matches, candidate_skills_count, internship_skills_count = calculate_similarity(candidate_profile, internship)
            
            recommendation_level = get_recommendation_level(similarity)
            explanation = generate_explanation(candidate_profile, internship, skill_matches, candidate_skills_count, internship_skills_count)
            
            recommendations.append({
                'internship': internship,
                'similarity_score': similarity,
                'recommendation': recommendation_level,
                'explanation': explanation,
                'skill_matches': skill_matches,
                'total_skills': internship_skills_count
            })
        
        # Sort by similarity score and get top 5
        recommendations.sort(key=lambda x: x['similarity_score'], reverse=True)
        top_recommendations = recommendations[:5]
        
        return jsonify({
            'success': True,
            'recommendations': top_recommendations
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/extract-resume', methods=['POST'])
def extract_resume():
    try:
        if 'resume' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded'}), 400
        
        file = request.files['resume']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        # Extract text from PDF
        text = ""
        if file.filename.endswith('.pdf'):
            pdf_reader = pypdf.PdfReader(io.BytesIO(file.read()))
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        else:
            text = file.read().decode('utf-8')
        
        # Simple keyword extraction for skills (this can be improved with NLP)
        common_skills = [
            'python', 'java', 'javascript', 'html', 'css', 'react', 'angular', 'node.js',
            'data analysis', 'machine learning', 'sql', 'excel', 'powerpoint', 'word',
            'communication', 'teamwork', 'leadership', 'problem solving', 'creativity',
            'accounting', 'finance', 'marketing', 'sales', 'research', 'writing',
            'photoshop', 'illustrator', 'cad', 'autocad', 'design', 'project management'
        ]
        
        found_skills = []
        text_lower = text.lower()
        for skill in common_skills:
            if skill in text_lower:
                found_skills.append(skill)
        
        # Extract education (simple regex patterns)
        education_patterns = [
            r'b\.?tech|bachelor.*technology|engineering',
            r'b\.?sc|bachelor.*science',
            r'b\.?com|bachelor.*commerce',
            r'b\.?a|bachelor.*arts',
            r'm\.?tech|master.*technology',
            r'm\.?sc|master.*science',
            r'mba|master.*business',
            r'diploma',
            r'12th|intermediate|higher.*secondary',
            r'10th|matriculation|secondary'
        ]
        
        education = "Not specified"
        for pattern in education_patterns:
            if re.search(pattern, text_lower):
                if 'tech' in pattern:
                    education = "B.Tech/Engineering"
                elif 'mba' in pattern:
                    education = "MBA"
                elif 'master' in pattern:
                    education = "Post Graduate"
                elif 'bachelor' in pattern:
                    education = "Graduate"
                elif 'diploma' in pattern:
                    education = "Diploma"
                elif '12th' in pattern:
                    education = "12th Pass"
                break
        
        return jsonify({
            'success': True,
            'extracted_data': {
                'skills': ', '.join(found_skills[:10]),  # Top 10 skills
                'education': education
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8080)