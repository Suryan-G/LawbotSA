# practice_areas.py - Enhanced Practice Area Management
class PracticeAreaManager:
    def __init__(self):
        self.practice_areas = {
            'Constitutional Law': {
                'icon': '⚖️',
                'color': '#dc2626',
                'keywords': [
                    'constitutional', 'rights', 'freedom', 'bill of rights', 
                    'dignity', 'equality', 'privacy', 'constitution',
                    'fundamental rights', 'constitutional court', 'human rights',
                    'constitutional principles', 'constitutional interpretation',
                    'constitutional review', 'constitutional validity'
                ],
                'description': 'Constitutional law cases including human rights, constitutional principles, and fundamental freedoms'
            },
            'Labour Law': {
                'icon': '👷',
                'color': '#2563eb', 
                'keywords': [
                    'dismissal', 'employment', 'labour', 'unfair', 'ccma', 
                    'workplace', 'union', 'worker', 'employee', 'employer',
                    'labour relations', 'collective bargaining', 'strike',
                    'industrial action', 'workplace harassment', 'retrenchment',
                    'labour dispute', 'employment contract', 'wage'
                ],
                'description': 'Employment and labour law including CCMA decisions, workplace rights, and labour disputes'
            },
            'Commercial Law': {
                'icon': '💼',
                'color': '#059669',
                'keywords': [
                    'contract', 'commercial', 'business', 'corporate', 
                    'breach', 'agreement', 'company', 'corporate governance',
                    'commercial transaction', 'business law', 'sale of goods',
                    'commercial litigation', 'commercial dispute', 'trade',
                    'consumer protection', 'competition law'
                ],
                'description': 'Commercial and business law including contracts, corporate governance, and commercial disputes'
            },
            'Criminal Law': {
                'icon': '⚔️',
                'color': '#7c3aed',
                'keywords': [
                    'criminal', 'evidence', 'sentencing', 'procedure', 
                    'bail', 'conviction', 'S v', 'state v', 'accused',
                    'criminal procedure', 'criminal evidence', 'sentence',
                    'appeal', 'magistrate', 'prosecution', 'defence',
                    'guilty', 'innocence', 'criminal trial'
                ],
                'description': 'Criminal law including procedure, evidence, sentencing, and constitutional criminal rights'
            },
            'Family Law': {
                'icon': '👨‍👩‍👧‍👦',
                'color': '#f59e0b',
                'keywords': [
                    'divorce', 'custody', 'maintenance', 'family', 
                    'children', 'domestic', 'marriage', 'matrimonial',
                    'child support', 'parental rights', 'family dispute',
                    'domestic violence', 'adoption', 'guardianship'
                ],
                'description': 'Family law including divorce, custody, maintenance, and domestic relations'
            },
            'Administrative Law': {
                'icon': '🏛️',
                'color': '#8b5cf6',
                'keywords': [
                    'administrative', 'government', 'public administration',
                    'administrative action', 'administrative decision',
                    'judicial review', 'administrative justice', 'PAJA',
                    'procedural fairness', 'administrative law', 'state',
                    'public body', 'administrative tribunal'
                ],
                'description': 'Administrative law including government decisions, judicial review, and administrative justice'
            }
        }
    
    def categorize_case(self, title, summary):
        """Automatically categorize a case based on its content with improved accuracy"""
        text = (title + ' ' + summary).lower()
        
        scores = {}
        for area_name, details in self.practice_areas.items():
            score = 0
            for keyword in details['keywords']:
                # Count keyword occurrences with weighting
                count = text.count(keyword.lower())
                if count > 0:
                    # Give higher weight to exact matches and longer keywords
                    weight = len(keyword.split()) * 2 if len(keyword.split()) > 1 else 1
                    score += count * weight
            
            scores[area_name] = score
        
        # Return highest scoring area, or 'General' if no matches
        if max(scores.values()) > 0:
            return max(scores, key=scores.get)
        return 'General'
    
    def get_practice_areas(self):
        """Get all practice areas with their details"""
        return self.practice_areas
    
    def get_area_stats(self, cases_data):
        """Get statistics for each practice area"""
        stats = {area: 0 for area in self.practice_areas.keys()}
        stats['General'] = 0
        
        for title, summary in cases_data:
            area = self.categorize_case(title, summary)
            stats[area] += 1
            
        return stats

# smart_legal_search.py - Enhanced Legal Intelligence System
import sqlite3
import re
from collections import defaultdict, Counter
import logging

logger = logging.getLogger(__name__)

class LegalIntelligence:
    def __init__(self):
        # Enhanced legal principles mapping with more sophisticated patterns
        self.legal_principles = {
            # Labour Law Principles
            'workplace_abuse': {
                'keywords': [
                    'workplace abuse', 'harassment', 'workplace harassment', 
                    'discrimination', 'hostile work environment', 'intimidation', 
                    'bullying', 'sexual harassment', 'workplace violence',
                    'unfair treatment', 'workplace victimization'
                ],
                'related_concepts': [
                    'unfair dismissal', 'workplace rights', 'dignity', 
                    'employment conditions', 'labour relations', 'employee rights',
                    'workplace safety', 'occupational health'
                ],
                'case_types': ['labour', 'constitutional', 'human rights'],
                'weight': 3
            },
            
            'overturn_labour_decisions': {
                'keywords': [
                    'overturn', 'review', 'set aside', 'ccma', 'arbitration', 
                    'labour dispute', 'arbitrator', 'commissioner', 'appeal',
                    'judicial review', 'reasonableness', 'sidumo'
                ],
                'related_concepts': [
                    'judicial review', 'administrative law', 'ccma powers', 
                    'arbitration standards', 'reasonableness test', 'procedural fairness'
                ],
                'case_types': ['labour', 'administrative'],
                'landmark_cases': ['Sidumo', 'Rustenburg'],
                'weight': 4
            },
            
            'unfair_dismissal': {
                'keywords': [
                    'unfair dismissal', 'termination', 'firing', 'employment termination',
                    'wrongful dismissal', 'constructive dismissal', 'retrenchment',
                    'dismissal procedure', 'fair dismissal'
                ],
                'related_concepts': [
                    'procedural fairness', 'substantive fairness', 'reinstatement', 
                    'compensation', 'labour relations act', 'disciplinary procedure'
                ],
                'case_types': ['labour', 'employment'],
                'weight': 3
            },
            
            # Constitutional Principles
            'human_dignity': {
                'keywords': [
                    'human dignity', 'dignity', 'human worth', 'respect', 
                    'degrading treatment', 'humiliating', 'inhuman treatment',
                    'fundamental dignity'
                ],
                'related_concepts': [
                    'constitutional rights', 'bill of rights', 'fundamental rights',
                    'human rights', 'constitutional values'
                ],
                'case_types': ['constitutional', 'human rights'],
                'landmark_cases': ['Makwanyane'],
                'weight': 4
            },
            
            'fair_trial': {
                'keywords': [
                    'fair trial', 'due process', 'procedural fairness', 
                    'natural justice', 'right to fair trial', 'fair hearing',
                    'judicial fairness', 'procedural justice'
                ],
                'related_concepts': [
                    'constitutional rights', 'criminal procedure', 'administrative justice',
                    'access to courts', 'right to legal representation'
                ],
                'case_types': ['constitutional', 'criminal', 'administrative'],
                'weight': 3
            },
            
            # Criminal Law Principles
            'sentencing_principles': {
                'keywords': [
                    'sentencing', 'punishment', 'penalty', 'sentence', 
                    'imprisonment', 'sentencing principles', 'criminal sanction',
                    'sentencing discretion', 'proportionality'
                ],
                'related_concepts': [
                    'proportionality', 'deterrence', 'rehabilitation', 'retribution',
                    'restorative justice', 'alternative sentencing'
                ],
                'case_types': ['criminal', 'constitutional'],
                'landmark_cases': ['Makwanyane'],
                'weight': 3
            },
            
            # Administrative Law Principles
            'administrative_justice': {
                'keywords': [
                    'administrative justice', 'administrative action', 
                    'administrative decision', 'PAJA', 'administrative review',
                    'government decision', 'public administration'
                ],
                'related_concepts': [
                    'procedural fairness', 'rationality', 'lawfulness',
                    'administrative law', 'judicial review'
                ],
                'case_types': ['administrative', 'constitutional'],
                'weight': 3
            },
            
            # Commercial Law Principles
            'contract_interpretation': {
                'keywords': [
                    'contract interpretation', 'contractual interpretation',
                    'contract', 'agreement', 'contractual terms', 'breach of contract',
                    'commercial contract', 'contract law'
                ],
                'related_concepts': [
                    'commercial law', 'business disputes', 'contractual obligations',
                    'contract enforcement', 'commercial litigation'
                ],
                'case_types': ['commercial', 'contract'],
                'weight': 2
            }
        }
        
        # Case connection patterns for finding related cases
        self.connection_patterns = {
            'cites': r'(cited|referring to|applied|followed|distinguished)',
            'overrules': r'(overruled|reversed|set aside|departed from)',
            'confirms': r'(confirmed|upheld|affirmed|endorsed)',
            'similar_facts': r'(similar|analogous|comparable|parallel|like case)'
        }

    def find_legal_principle(self, search_query):
        """Enhanced legal principle identification with better scoring"""
        query_lower = search_query.lower()
        best_match = None
        best_score = 0
        
        for principle, data in self.legal_principles.items():
            score = 0
            
            # Direct keyword matching with weighting
            for keyword in data['keywords']:
                if keyword in query_lower:
                    # Longer keywords get higher weight
                    keyword_weight = len(keyword.split()) * data.get('weight', 1)
                    score += keyword_weight * 2
            
            # Related concept matching
            for concept in data['related_concepts']:
                if concept in query_lower:
                    score += data.get('weight', 1)
            
            # Landmark case matching (highest weight)
            if 'landmark_cases' in data:
                for case in data['landmark_cases']:
                    if case.lower() in query_lower:
                        score += data.get('weight', 1) * 3
            
            if score > best_score:
                best_score = score
                best_match = principle
        
        return best_match, best_score

    def smart_search(self, query):
        """Enhanced search with better result ranking and relevance"""
        try:
            conn = sqlite3.connect('lawbot.db')
            cursor = conn.cursor()
            
            # Identify legal principle
            principle, principle_score = self.find_legal_principle(query)
            
            results = []
            seen_citations = set()
            
            # Phase 1: Principle-based search (if principle identified)
            if principle and principle_score > 0:
                principle_data = self.legal_principles[principle]
                
                # Search using principle keywords
                search_terms = (
                    principle_data['keywords'] + 
                    principle_data['related_concepts'][:5] +  # Limit related concepts
                    principle_data.get('landmark_cases', [])
                )
                
                for term in search_terms[:10]:  # Limit search terms
                    cursor.execute('''
                        SELECT DISTINCT citation, title, court, summary, year
                        FROM cases 
                        WHERE (title LIKE ? OR summary LIKE ?)
                        AND citation NOT IN ({})
                    '''.format(','.join(['?' for _ in seen_citations])), 
                    [f'%{term}%', f'%{term}%'] + list(seen_citations))
                    
                    term_results = cursor.fetchall()
                    for result in term_results:
                        if result[0] not in seen_citations:
                            results.append(result)
                            seen_citations.add(result[0])
            
            # Phase 2: Direct text search
            cursor.execute('''
                SELECT DISTINCT citation, title, court, summary, year
                FROM cases 
                WHERE (title LIKE ? OR summary LIKE ?)
                AND citation NOT IN ({})
                ORDER BY 
                    CASE WHEN court = 'Constitutional Court' THEN 1 ELSE 2 END,
                    year DESC
            '''.format(','.join(['?' for _ in seen_citations])), 
            [f'%{query}%', f'%{query}%'] + list(seen_citations))
            
            direct_results = cursor.fetchall()
            for result in direct_results:
                if result[0] not in seen_citations:
                    results.append(result)
                    seen_citations.add(result[0])
            
            conn.close()
            
            # Enhanced result ranking
            ranked_results = self._rank_results(results, query, principle)
            
            # Convert to expected format (without year for backward compatibility)
            formatted_results = []
            for citation, title, court, summary, year in ranked_results:
                formatted_results.append((citation, title, court, summary))
            
            return formatted_results, principle
            
        except Exception as e:
            logger.error(f"Smart search error: {e}")
            return [], None

    def _rank_results(self, results, query, principle):
        """Advanced result ranking algorithm"""
        scored_results = []
        query_lower = query.lower()
        
        for citation, title, court, summary, year in results:
            score = 0
            
            # Court hierarchy scoring
            if 'Constitutional Court' in court:
                score += 100
            elif 'Supreme Court of Appeal' in court:
                score += 50
            elif 'High Court' in court:
                score += 25
            
            # Recency scoring (newer cases get slight preference)
            if year:
                score += min(year - 1990, 30)  # Cap at 30 points for recency
            
            # Query relevance scoring
            title_lower = title.lower()
            summary_lower = summary.lower()
            
            # Title matching (high weight)
            query_words = query_lower.split()
            for word in query_words:
                if len(word) > 2:  # Skip very short words
                    if word in title_lower:
                        score += 20
                    if word in summary_lower:
                        score += 10
            
            # Principle-based bonus
            if principle:
                principle_data = self.legal_principles.get(principle, {})
                for keyword in principle_data.get('keywords', [])[:5]:
                    if keyword in title_lower or keyword in summary_lower:
                        score += 15
            
            # Landmark case bonus
            landmark_indicators = ['landmark', 'leading case', 'established', 'seminal']
            for indicator in landmark_indicators:
                if indicator in summary_lower:
                    score += 25
                    break
            
            scored_results.append((score, citation, title, court, summary, year))
        
        # Sort by score (descending) and return without score
        scored_results.sort(key=lambda x: x[0], reverse=True)
        return [(item[1], item[2], item[3], item[4], item[5]) for item in scored_results]

    def find_related_cases(self, citation):
        """Enhanced related case finding with better algorithms"""
        try:
            conn = sqlite3.connect('lawbot.db')
            cursor = conn.cursor()
            
            # Get the main case details
            cursor.execute('''
                SELECT title, summary, court, year FROM cases WHERE citation = ?
            ''', (citation,))
            
            main_case = cursor.fetchone()
            if not main_case:
                return []
            
            title, summary, court, year = main_case
            case_text = (title + ' ' + summary).lower()
            
            # Extract key legal terms and concepts
            legal_terms = self._extract_legal_terms(case_text)
            
            related_cases = []
            seen_citations = set([citation])  # Exclude the main case
            
            # Search by extracted terms
            for term, weight in legal_terms[:8]:  # Top 8 terms
                cursor.execute('''
                    SELECT citation, title, court, summary 
                    FROM cases 
                    WHERE (title LIKE ? OR summary LIKE ?)
                    AND citation != ?
                    AND citation NOT IN ({})
                    LIMIT 3
                '''.format(','.join(['?' for _ in seen_citations])),
                [f'%{term}%', f'%{term}%', citation] + list(seen_citations))
                
                term_results = cursor.fetchall()
                for result in term_results:
                    if result[0] not in seen_citations:
                        related_cases.append(result)
                        seen_citations.add(result[0])
            
            # Same court preference
            if len(related_cases) < 10:
                cursor.execute('''
                    SELECT citation, title, court, summary 
                    FROM cases 
                    WHERE court = ? AND citation != ?
                    AND citation NOT IN ({})
                    ORDER BY RANDOM()
                    LIMIT ?
                '''.format(','.join(['?' for _ in seen_citations])),
                [court, citation] + list(seen_citations) + [max(0, 5 - len(related_cases))])
                
                court_results = cursor.fetchall()
                for result in court_results:
                    if result[0] not in seen_citations:
                        related_cases.append(result)
                        seen_citations.add(result[0])
            
            conn.close()
            return related_cases[:10]  # Return top 10 related cases
            
        except Exception as e:
            logger.error(f"Related cases error: {e}")
            return []

    def _extract_legal_terms(self, text):
        """Extract and rank legal terms from case text"""
        # Common legal terms with weights
        legal_keywords = {
            'constitutional': 5, 'rights': 4, 'court': 3, 'law': 2,
            'dismissal': 5, 'employment': 4, 'labour': 4, 'ccma': 5,
            'contract': 4, 'commercial': 3, 'business': 3, 'agreement': 4,
            'criminal': 4, 'sentence': 3, 'evidence': 4, 'procedure': 3,
            'family': 3, 'divorce': 4, 'custody': 4, 'maintenance': 3,
            'administrative': 4, 'government': 3, 'review': 3, 'fairness': 4,
            'dignity': 5, 'equality': 4, 'freedom': 4, 'justice': 4,
            'appeal': 3, 'judgment': 2, 'decision': 2, 'ruling': 3
        }
        
        # Count term occurrences
        term_counts = Counter()
        words = re.findall(r'\b\w+\b', text)
        
        for word in words:
            word_lower = word.lower()
            if word_lower in legal_keywords and len(word_lower) > 3:
                weight = legal_keywords[word_lower]
                term_counts[word_lower] += weight
        
        # Return sorted terms by count
        return term_counts.most_common()

# requirements.txt - Dependencies
"""
Flask==2.3.3
sqlite3
python-dateutil
"""

# run_professional.py - Production startup script
"""
#!/usr/bin/env python3
'''
LawBot SA Professional - Production Startup Script
Run this file to start the professional legal research platform
'''

import os
import sys
import logging
from datetime import datetime

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def setup_logging():
    '''Setup professional logging'''
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('lawbot.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )

def main():
    '''Main startup function'''
    setup_logging()
    logger = logging.getLogger(__name__)
    
    print("🏛️" + "="*50)
    print("  LawBot SA - Legal Research Platform")
    print("  South African Case Law Database")
    print("="*52)
    print(f"⏰ Starting at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("🔧 Initializing professional components...")
    
    try:
        # Import and run the application
        from app import app, init_db
        
        # Initialize database
        logger.info("📊 Initializing professional database...")
        init_db()
        
        # Start the server
        logger.info("🚀 Starting professional Flask application...")
        print("✅ LawBot SA Professional is ready!")
        print("🌐 Access at: http://localhost:5000")
        print("📱 Mobile ready: http://[your-ip]:5000")
        print("🛑 Press Ctrl+C to stop")
        print("="*62)
        
        app.run(
            debug=False,  # Production mode
            host='0.0.0.0',  # Allow external connections
            port=5000,
            threaded=True
        )
        
    except KeyboardInterrupt:
        logger.info("👋 LawBot SA Professional stopped by user")
        print("\n👋 LawBot SA Professional stopped. Goodbye!")
    except Exception as e:
        logger.error(f"❌ Startup error: {e}")
        print(f"\n❌ Error starting LawBot SA: {e}")
        print("💡 Check the logs for more details")

if __name__ == '__main__':
    main()
"""