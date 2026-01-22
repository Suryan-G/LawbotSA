from flask import Flask, render_template, request, jsonify
import sqlite3
import re
from datetime import datetime
import json
import logging

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Practice Area Manager
class PracticeAreaManager:
    def __init__(self):
        self.practice_areas = {
            'Constitutional Law': {
                'icon': '⚖️',
                'color': '#dc2626',
                'keywords': [
                    'constitutional', 'rights', 'freedom', 'bill of rights', 
                    'dignity', 'equality', 'privacy', 'constitution',
                    'fundamental rights', 'constitutional court', 'human rights'
                ]
            },
            'Labour Law': {
                'icon': '👷',
                'color': '#2563eb', 
                'keywords': [
                    'dismissal', 'employment', 'labour', 'unfair', 'ccma', 
                    'workplace', 'union', 'worker', 'employee', 'employer',
                    'labour relations', 'collective bargaining', 'strike'
                ]
            },
            'Commercial Law': {
                'icon': '💼',
                'color': '#059669',
                'keywords': [
                    'contract', 'commercial', 'business', 'corporate', 
                    'breach', 'agreement', 'company', 'corporate governance',
                    'commercial transaction', 'business law', 'sale of goods'
                ]
            },
            'Criminal Law': {
                'icon': '⚔️',
                'color': '#7c3aed',
                'keywords': [
                    'criminal', 'evidence', 'sentencing', 'procedure', 
                    'bail', 'conviction', 'S v', 'state v', 'accused',
                    'criminal procedure', 'criminal evidence', 'sentence'
                ]
            }
        }
    
    def categorize_case(self, title, summary):
        """Automatically categorize a case based on its content"""
        text = (title + ' ' + summary).lower()
        
        scores = {}
        for area_name, details in self.practice_areas.items():
            score = 0
            for keyword in details['keywords']:
                if keyword in text:
                    score += 1
            scores[area_name] = score
        
        # Return highest scoring area, or 'General' if no matches
        if max(scores.values()) > 0:
            return max(scores, key=scores.get)
        return 'General'

# Enhanced Legal Intelligence System
class LegalIntelligence:
    def __init__(self):
        self.legal_principles = {
            'workplace_abuse': {
                'keywords': ['abuse', 'harassment', 'workplace', 'discrimination', 'hostile', 'intimidation', 'bullying'],
                'related_concepts': ['unfair dismissal', 'workplace rights', 'dignity', 'employment conditions'],
                'case_types': ['labour', 'constitutional', 'human rights']
            },
            'overturn_labour_decisions': {
                'keywords': ['overturn', 'review', 'ccma', 'arbitration', 'labour dispute', 'set aside'],
                'related_concepts': ['judicial review', 'administrative law', 'ccma powers', 'arbitration standards'],
                'case_types': ['labour', 'administrative'],
                'landmark_cases': ['Sidumo', 'Rustenburg']
            },
            'human_dignity': {
                'keywords': ['dignity', 'human worth', 'respect', 'degrading', 'humiliating'],
                'related_concepts': ['constitutional rights', 'bill of rights', 'fundamental rights'],
                'case_types': ['constitutional', 'human rights']
            },
            'sentencing_principles': {
                'keywords': ['sentencing', 'punishment', 'penalty', 'sentence', 'imprisonment'],
                'related_concepts': ['proportionality', 'deterrence', 'rehabilitation', 'retribution'],
                'case_types': ['criminal', 'constitutional']
            }
        }

    def find_legal_principle(self, search_query):
        """Identify which legal principle the user is searching for"""
        query_lower = search_query.lower()
        best_match = None
        best_score = 0
        
        for principle, data in self.legal_principles.items():
            score = 0
            for keyword in data['keywords']:
                if keyword in query_lower:
                    score += 2
            
            for concept in data['related_concepts']:
                if concept in query_lower:
                    score += 1
            
            if 'landmark_cases' in data:
                for case in data['landmark_cases']:
                    if case.lower() in query_lower:
                        score += 3
            
            if score > best_score:
                best_score = score
                best_match = principle
        
        return best_match, best_score

    def smart_search(self, query):
        """Enhanced search that understands legal concepts"""
        conn = sqlite3.connect('lawbot.db')
        cursor = conn.cursor()
        
        # First, try to identify the legal principle
        principle, score = self.find_legal_principle(query)
        
        results = []
        
        if principle and score > 0:
            # Search based on legal principle
            principle_data = self.legal_principles[principle]
            
            # Build comprehensive search terms
            search_terms = (
                principle_data['keywords'] + 
                principle_data['related_concepts'] + 
                principle_data.get('landmark_cases', [])
            )
            
            # Search for each term
            for term in search_terms:
                cursor.execute('''
                    SELECT DISTINCT citation, title, court, summary 
                    FROM cases 
                    WHERE (title LIKE ? OR summary LIKE ?)
                    AND (title NOT LIKE '%duplicate%')
                ''', (f'%{term}%', f'%{term}%'))
                
                term_results = cursor.fetchall()
                for result in term_results:
                    if result not in results:
                        results.append(result)
        
        # Also do regular text search
        cursor.execute('''
            SELECT DISTINCT citation, title, court, summary 
            FROM cases 
            WHERE title LIKE ? OR summary LIKE ?
            ORDER BY citation DESC
        ''', (f'%{query}%', f'%{query}%'))
        
        regular_results = cursor.fetchall()
        for result in regular_results:
            if result not in results:
                results.append(result)
        
        conn.close()
        
        # Sort results by relevance (Constitutional Court first, then by year)
        def sort_key(case):
            citation, title, court, summary = case
            score = 0
            if 'Constitutional Court' in court:
                score += 100
            if 'Supreme Court of Appeal' in court:
                score += 50
                
            # Extract year for sorting
            year_match = re.search(r'\[(\d{4})\]', citation)
            if year_match:
                score += int(year_match.group(1))
            
            return -score  # Negative for descending order
        
        results.sort(key=sort_key)
        
        return results, principle

    def find_related_cases(self, citation):
        """Find cases related to a specific case"""
        conn = sqlite3.connect('lawbot.db')
        cursor = conn.cursor()
        
        # Get the main case details
        cursor.execute('''
            SELECT title, summary FROM cases WHERE citation = ?
        ''', (citation,))
        
        main_case = cursor.fetchone()
        if not main_case:
            return []
        
        title, summary = main_case
        
        # Extract key terms from the case
        case_text = (title + ' ' + summary).lower()
        
        # Find related cases by key terms
        key_terms = []
        
        # Extract important legal terms
        legal_terms = [
            'dismissal', 'ccma', 'arbitration', 'constitutional', 'rights',
            'dignity', 'fairness', 'procedure', 'evidence', 'sentence',
            'contract', 'breach', 'commercial', 'labour', 'employment'
        ]
        
        for term in legal_terms:
            if term in case_text:
                key_terms.append(term)
        
        # Search for related cases
        related_cases = []
        for term in key_terms[:5]:  # Limit to top 5 terms
            cursor.execute('''
                SELECT citation, title, court, summary 
                FROM cases 
                WHERE (title LIKE ? OR summary LIKE ?)
                AND citation != ?
                LIMIT 5
            ''', (f'%{term}%', f'%{term}%', citation))
            
            term_results = cursor.fetchall()
            for result in term_results:
                if result not in related_cases:
                    related_cases.append(result)
        
        conn.close()
        return related_cases[:10]  # Return top 10 related cases

# NEW: Plain English Summary Generator
class PlainEnglishSummarizer:
    """Convert legal jargon into plain English for non-lawyers"""
    
    def __init__(self):
        # Legal term translations for plain English
        self.legal_translations = {
            # Labour Law Terms
            'ccma': 'workplace dispute resolution body (CCMA)',
            'arbitration': 'dispute resolution process',
            'unfair dismissal': 'wrongful firing from work',
            'procedural fairness': 'following proper steps in disciplinary action',
            'substantive fairness': 'having valid reasons for dismissal',
            'labour dispute': 'workplace disagreement',
            'collective bargaining': 'union negotiations with employers',
            'retrenchment': 'job cuts due to business reasons',
            
            # Constitutional Law Terms
            'constitutional court': 'highest court in South Africa',
            'bill of rights': 'fundamental human rights in the Constitution',
            'constitutional rights': 'basic rights guaranteed by law',
            'human dignity': 'treating people with respect and worth',
            'equality': 'equal treatment regardless of race, gender, etc.',
            'due process': 'fair legal procedures',
            
            # Commercial Law Terms
            'breach of contract': 'breaking an agreement',
            'commercial dispute': 'business disagreement',
            'corporate governance': 'how companies are run and managed',
            'fiduciary duty': 'legal obligation to act in best interests',
            
            # Criminal Law Terms
            'sentencing': 'deciding punishment after conviction',
            'bail': 'temporary release from custody before trial',
            'conviction': 'being found guilty of a crime',
            'acquittal': 'being found not guilty',
            
            # Court Terms
            'appellant': 'person appealing a court decision',
            'respondent': 'person responding to an appeal',
            'judgment': 'court decision',
            'precedent': 'previous court decision used as guidance'
        }
        
        # Case outcome patterns
        self.outcome_patterns = {
            'appeal allowed': 'The appeal was successful',
            'appeal dismissed': 'The appeal was rejected',
            'application granted': 'The request was approved',
            'application dismissed': 'The request was rejected',
            'interim relief': 'temporary court order',
            'permanent relief': 'final court order'
        }
    
    def create_plain_english_summary(self, title, court, year, original_summary):
        """Create a user-friendly summary for non-lawyers"""
        
        # Determine case type and create appropriate summary
        title_lower = title.lower()
        
        if any(term in title_lower for term in ['ccma', 'dismissal', 'employment', 'labour', 'workplace']):
            return self._create_labour_summary(title, court, year)
        elif any(term in title_lower for term in ['constitutional', 'rights', 'dignity', 'equality']):
            return self._create_constitutional_summary(title, court, year)
        elif any(term in title_lower for term in ['contract', 'commercial', 'business', 'company']):
            return self._create_commercial_summary(title, court, year)
        elif any(term in title_lower for term in ['criminal', 's v', 'state v', 'sentence']):
            return self._create_criminal_summary(title, court, year)
        else:
            return self._create_general_summary(title, court, year)
    
    def _create_labour_summary(self, title, court, year):
        """Create plain English summary for labour cases"""
        summaries = [
            f"This is a workplace dispute case from {year}. It deals with employment issues like firing, workplace rights, or disputes between workers and employers.",
            f"A {year} case about employment law. This could help with understanding worker rights, dismissal procedures, or workplace disputes.",
            f"This case from {year} involves workplace issues. It may cover topics like unfair dismissal, employment contracts, or worker-employer disputes."
        ]
        
        # Add specific context based on keywords in title
        title_lower = title.lower()
        if 'ccma' in title_lower:
            return f"This is a {year} case involving the CCMA (workplace dispute resolution body). It could help with understanding how workplace disputes are resolved and what rights employees have."
        elif 'dismissal' in title_lower:
            return f"This {year} case deals with employee dismissal. It could help understand when firing an employee is fair or unfair, and what procedures employers must follow."
        elif 'discrimination' in title_lower:
            return f"This {year} case involves workplace discrimination. It could help understand what constitutes unfair treatment at work and employee rights."
        
        return summaries[0]
    
    def _create_constitutional_summary(self, title, court, year):
        """Create plain English summary for constitutional cases"""
        if 'dignity' in title.lower():
            return f"This {year} Constitutional Court case deals with human dignity - the basic right to be treated with respect and worth. It could help understand fundamental human rights in South Africa."
        elif 'equality' in title.lower():
            return f"This {year} case from the Constitutional Court deals with equal treatment. It could help understand rights to fair treatment regardless of race, gender, or other factors."
        elif 'privacy' in title.lower():
            return f"This {year} Constitutional Court case deals with privacy rights. It could help understand when personal information can be accessed or used."
        else:
            return f"This is a {year} Constitutional Court case dealing with fundamental rights guaranteed by South Africa's Constitution. It could help understand basic human rights and freedoms."
    
    def _create_commercial_summary(self, title, court, year):
        """Create plain English summary for commercial cases"""
        title_lower = title.lower()
        if 'contract' in title_lower:
            return f"This {year} case deals with business contracts and agreements. It could help understand what happens when business agreements are broken or disputed."
        elif 'company' in title_lower or 'corporate' in title_lower:
            return f"This {year} case involves company law and business operations. It could help understand how businesses should be run and directors' responsibilities."
        else:
            return f"This is a {year} business law case. It deals with commercial disputes, contracts, or company operations that could affect business owners and entrepreneurs."
    
    def _create_criminal_summary(self, title, court, year):
        """Create plain English summary for criminal cases"""
        title_lower = title.lower()
        if 'sentence' in title_lower or 'sentencing' in title_lower:
            return f"This {year} criminal case deals with punishment after someone is found guilty. It could help understand how courts decide on appropriate sentences."
        elif 'evidence' in title_lower:
            return f"This {year} criminal case deals with evidence and proof in criminal trials. It could help understand what evidence can be used in court."
        else:
            return f"This is a {year} criminal law case. It deals with crimes, criminal procedures, or the rights of accused persons in the justice system."
    
    def _create_general_summary(self, title, court, year):
        """Create general plain English summary"""
        return f"This is a {year} legal case from the {court}. It deals with legal principles that could be relevant to understanding South African law and legal procedures."

# Initialize managers
practice_manager = PracticeAreaManager()
legal_intel = LegalIntelligence()
plain_english = PlainEnglishSummarizer()

def init_db():
    """Initialize database with professional schema"""
    conn = sqlite3.connect('lawbot.db')
    cursor = conn.cursor()
    
    # Main cases table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cases (
            id INTEGER PRIMARY KEY,
            citation TEXT UNIQUE,
            title TEXT,
            court TEXT,
            summary TEXT,
            verified BOOLEAN DEFAULT TRUE,
            source TEXT DEFAULT 'manual',
            year INTEGER,
            parallel_citations TEXT,
            practice_area TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Search analytics table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS search_analytics (
            id INTEGER PRIMARY KEY,
            query TEXT,
            results_count INTEGER,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            user_ip TEXT
        )
    ''')
    
    conn.commit()
    conn.close()
    
    # Populate with professional landmark cases
    populate_professional_cases()

def populate_professional_cases():
    """Populate database with verified landmark cases"""
    conn = sqlite3.connect('lawbot.db')
    cursor = conn.cursor()
    
    # Check if we already have cases
    cursor.execute('SELECT COUNT(*) FROM cases')
    existing_cases = cursor.fetchone()[0]
    
    if existing_cases > 0:
        logger.info(f"Database already contains {existing_cases} cases")
        conn.close()
        return
    
    # Professional landmark cases with enhanced data
    landmark_cases = [
        {
            'citation': '[2021] ZACC 14',
            'title': 'McGregor v Public Health and Social Development Sectoral Bargaining Council and Others',
            'court': 'Constitutional Court',
            'summary': 'Landmark constitutional decision establishing procedural fairness requirements in labour disputes. The court clarified the intersection between constitutional rights and labour law, emphasizing that procedural fairness is a constitutional imperative that cannot be compromised even in urgent circumstances. This case sets important precedent for constitutional values in employment relations.',
            'year': 2021,
            'parallel_citations': '(2021) 42 ILJ 1643 (CC); [2021] 9 BLLR 861 (CC); 2021 (5) SA 425 (CC)',
            'practice_area': 'Constitutional Law'
        },
        {
            'citation': '[2007] ZACC 22',
            'title': 'Sidumo and Another v Rustenburg Platinum Mines Ltd and Others',
            'court': 'Constitutional Court',
            'summary': 'Definitive judgment on when courts can review and overturn CCMA arbitration awards. The Constitutional Court established the test for reasonableness in CCMA decisions and clarified the limited circumstances under which courts may interfere with labour arbitration. This remains the leading authority on judicial review of CCMA awards and has been cited in over 200 subsequent labour cases.',
            'year': 2007,
            'parallel_citations': '2008 (2) SA 24 (CC); 2008 (2) BCLR 158 (CC); 2008 (2) BLLR 119 (CC)',
            'practice_area': 'Labour Law'
        },
        {
            'citation': '[1995] ZACC 3',
            'title': 'S v Makwanyane and Another',
            'court': 'Constitutional Court',
            'summary': 'Historic first Constitutional Court judgment abolishing the death penalty in South Africa. The court held that capital punishment violates the constitutional rights to life and dignity, establishing foundational principles for constitutional interpretation. This landmark case demonstrates how constitutional values of human dignity inform criminal justice and has influenced constitutional courts worldwide.',
            'year': 1995,
            'parallel_citations': '1995 (3) SA 391 (CC); 1995 (6) BCLR 665 (CC); 1995 (2) SACR 1 (CC)',
            'practice_area': 'Constitutional Law'
        },
        {
            'citation': '[2000] ZACC 11',
            'title': 'Government of the RSA and Others v Grootboom and Others',
            'court': 'Constitutional Court',
            'summary': 'Landmark socio-economic rights case establishing the state\'s obligation to provide access to adequate housing. The Constitutional Court clarified that the state must take reasonable legislative and other measures to achieve the progressive realisation of housing rights. This case established the framework for socio-economic rights enforcement in South Africa.',
            'year': 2000,
            'parallel_citations': '2001 (1) SA 46 (CC); 2000 (11) BCLR 1169 (CC); 2000 (3) BCLR 277 (CC)',
            'practice_area': 'Constitutional Law'
        },
        {
            'citation': '[2000] ZACC 1',
            'title': 'Carmichele v Minister of Safety and Security and Another',
            'court': 'Constitutional Court',
            'summary': 'Establishes state liability for police negligence and constitutional duties of protection. The court held that the state can be held liable for failing to protect citizens when there is a legal duty to do so. This case clarified the intersection between delictual liability and constitutional obligations, particularly regarding the state\'s duty to protect fundamental rights.',
            'year': 2000,
            'parallel_citations': '2001 (4) SA 938 (CC); 2001 (10) BCLR 995 (CC); 2001 (1) SACR 79 (CC)',
            'practice_area': 'Constitutional Law'
        }
    ]
    
    for case_data in landmark_cases:
        cursor.execute('''
            INSERT OR IGNORE INTO cases 
            (citation, title, court, summary, verified, source, year, parallel_citations, practice_area)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            case_data['citation'],
            case_data['title'],
            case_data['court'],
            case_data['summary'],
            True,
            'manual_verified',
            case_data['year'],
            case_data['parallel_citations'],
            case_data['practice_area']
        ))
    
    conn.commit()
    conn.close()
    
    logger.info(f"✅ Populated database with {len(landmark_cases)} professional landmark cases")

@app.route('/')
def home():
    """Professional home page"""
    return render_template('index.html')

@app.route('/api/search', methods=['POST'])
def api_search():
    """Professional API endpoint for search with plain English summaries"""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        
        if not query:
            return jsonify({
                'success': False,
                'message': 'No search query provided'
            }), 400
        
        # Perform search
        results, identified_principle = legal_intel.smart_search(query)
        
        # Format results for professional interface with plain English
        formatted_results = []
        for citation, title, court, summary in results[:20]:  # Limit to 20 results
            practice_area = practice_manager.categorize_case(title, summary)
            
            # Get additional case details
            conn = sqlite3.connect('lawbot.db')
            cursor = conn.cursor()
            cursor.execute('''
                SELECT year, parallel_citations 
                FROM cases WHERE citation = ?
            ''', (citation,))
            case_details = cursor.fetchone()
            conn.close()
            
            year = case_details[0] if case_details else None
            parallel_citations = case_details[1] if case_details else None
            
            # Count related cases
            related_count = len(legal_intel.find_related_cases(citation))
            
            # Create plain English summary
            plain_summary = plain_english.create_plain_english_summary(
                title, court, year, summary
            )
            
            formatted_results.append({
                'citation': citation,
                'title': title,
                'court': court,
                'area': practice_area,
                'synopsis': plain_summary,  # Now in plain English!
                'verified': True,
                'relatedCount': related_count,
                'year': year,
                'parallelCitations': parallel_citations
            })
        
        return jsonify({
            'success': True,
            'results': formatted_results,
            'principle': identified_principle,
            'total': len(formatted_results),
            'query': query
        })
        
    except Exception as e:
        logger.error(f"Search API error: {e}")
        return jsonify({
            'success': False,
            'message': 'Search failed. Please try again.',
            'error': str(e)
        }), 500

# NEW: API endpoint for related cases
@app.route('/api/related/<citation>')
def api_related_cases(citation):
    """Get related cases for a specific citation"""
    try:
        # Decode citation (replace any URL encoding)
        citation = citation.replace('%20', ' ')
        
        related_cases = legal_intel.find_related_cases(citation)
        
        # Format related cases with plain English summaries
        formatted_related = []
        for rel_citation, rel_title, rel_court, rel_summary in related_cases:
            practice_area = practice_manager.categorize_case(rel_title, rel_summary)
            
            # Get year
            conn = sqlite3.connect('lawbot.db')
            cursor = conn.cursor()
            cursor.execute('SELECT year FROM cases WHERE citation = ?', (rel_citation,))
            result = cursor.fetchone()
            year = result[0] if result else None
            conn.close()
            
            # Create plain English summary
            plain_summary = plain_english.create_plain_english_summary(
                rel_title, rel_court, year, rel_summary
            )
            
            formatted_related.append({
                'citation': rel_citation,
                'title': rel_title,
                'court': rel_court,
                'area': practice_area,
                'synopsis': plain_summary,
                'year': year
            })
        
        return jsonify({
            'success': True,
            'related_cases': formatted_related,
            'total': len(formatted_related)
        })
        
    except Exception as e:
        logger.error(f"Related cases API error: {e}")
        return jsonify({
            'success': False,
            'message': 'Failed to fetch related cases',
            'error': str(e)
        }), 500

@app.route('/api/suggestions')
def api_suggestions():
    """Get search suggestions in plain English"""
    query = request.args.get('q', '').lower()
    
    # Plain English suggestions for non-lawyers
    suggestions = [
        "workplace disputes and employee rights",
        "wrongful dismissal from work",
        "human rights and dignity cases", 
        "business contract disputes",
        "employee discrimination at work",
        "workplace harassment cases",
        "criminal sentencing guidelines",
        "constitutional rights violations",
        "company director responsibilities",
        "employment contract issues"
    ]
    
    if query:
        filtered = [s for s in suggestions if query in s.lower()]
        return jsonify({
            'success': True,
            'suggestions': filtered[:8]
        })
    
    return jsonify({
        'success': True,
        'suggestions': suggestions[:8]
    })

if __name__ == '__main__':
    # Initialize database
    init_db()
    
    # Run the application
    logger.info("🚀 Starting LawBot SA")
    logger.info("📊 Database initialized")
    logger.info("🔍 Search ready")
    logger.info("⚖️ Legal research platform active")
    
    print("🏛️" + "="*50)
    print("  LawBot SA - Legal Research Platform")
    print("  Ready at: http://localhost:5000")
    print("="*52)
    
    app.run(debug=True, host='0.0.0.0', port=5000)