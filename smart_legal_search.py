import sqlite3
import re
from collections import defaultdict

class LegalIntelligence:
    def __init__(self):
        # Map legal principles to search patterns and related concepts
        self.legal_principles = {
            # Labour Law Principles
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
            
            'unfair_dismissal': {
                'keywords': ['unfair dismissal', 'termination', 'firing', 'employment end', 'wrongful dismissal'],
                'related_concepts': ['procedural fairness', 'substantive fairness', 'reinstatement', 'compensation'],
                'case_types': ['labour', 'employment']
            },
            
            # Constitutional Principles
            'human_dignity': {
                'keywords': ['dignity', 'human worth', 'respect', 'degrading', 'humiliating'],
                'related_concepts': ['constitutional rights', 'bill of rights', 'fundamental rights'],
                'case_types': ['constitutional', 'human rights']
            },
            
            'fair_trial': {
                'keywords': ['fair trial', 'due process', 'procedural fairness', 'natural justice'],
                'related_concepts': ['constitutional rights', 'criminal procedure', 'administrative justice'],
                'case_types': ['constitutional', 'criminal', 'administrative']
            },
            
            # Criminal Law Principles
            'sentencing_principles': {
                'keywords': ['sentencing', 'punishment', 'penalty', 'sentence', 'imprisonment'],
                'related_concepts': ['proportionality', 'deterrence', 'rehabilitation', 'retribution'],
                'case_types': ['criminal', 'constitutional']
            },
            
            # Commercial Law Principles
            'contract_interpretation': {
                'keywords': ['contract', 'interpretation', 'agreement', 'terms', 'breach'],
                'related_concepts': ['commercial law', 'business disputes', 'contractual obligations'],
                'case_types': ['commercial', 'contract']
            }
        }
        
        # Case connection patterns
        self.connection_patterns = {
            'cites': r'(cited|referred to|applied|followed|distinguished)',
            'overrules': r'(overruled|reversed|set aside)',
            'confirms': r'(confirmed|upheld|affirmed)',
            'similar_facts': r'(similar|analogous|comparable|parallel)'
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
                    score += 2  # Direct keyword match
            
            for concept in data['related_concepts']:
                if concept in query_lower:
                    score += 1  # Related concept match
            
            if 'landmark_cases' in data:
                for case in data['landmark_cases']:
                    if case.lower() in query_lower:
                        score += 3  # Landmark case mention
            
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

    def get_comprehensive_citation(self, citation):
        """Get comprehensive citation information"""
        # This would normally fetch from a comprehensive database
        # For now, we'll enhance the basic citation
        
        conn = sqlite3.connect('lawbot.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT citation, title, court, summary FROM cases WHERE citation = ?
        ''', (citation,))
        
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            return None
        
        citation, title, court, summary = result
        
        # Generate comprehensive citation format
        # This is a simplified version - in practice you'd have parallel citations
        comprehensive = {
            'main_citation': citation,
            'title': title,
            'court': court,
            'summary': summary,
            'parallel_citations': [
                # These would come from your database
                f"{citation.replace('ZACC', 'BCLR')} (CC)",
                f"{citation} SA (CC)" if 'ZACC' in citation else citation
            ]
        }
        
        return comprehensive

def enhance_database_with_legal_intelligence():
    """Add legal intelligence data to existing cases"""
    
    legal_intel = LegalIntelligence()
    
    # Enhanced case descriptions with legal principles
    enhanced_cases = {
        'Sidumo': {
            'legal_principles': ['overturn_labour_decisions', 'ccma_review', 'arbitration_standards'],
            'enhanced_summary': 'Contains information about when courts can overturn labour dispute decisions and the standards for reviewing CCMA arbitration awards. Establishes the test for judicial review of CCMA decisions.',
            'related_concepts': ['judicial review', 'administrative law', 'labour dispute resolution', 'CCMA powers']
        },
        
        'Makwanyane': {
            'legal_principles': ['sentencing_principles', 'human_dignity', 'constitutional_rights'],
            'enhanced_summary': 'Contains information about constitutional sentencing principles and human dignity. Establishes that the death penalty violates constitutional rights to life and dignity.',
            'related_concepts': ['capital punishment', 'constitutional rights', 'human dignity', 'sentencing']
        }
    }
    
    conn = sqlite3.connect('lawbot.db')
    cursor = conn.cursor()
    
    # Add legal_principles table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS legal_principles (
            id INTEGER PRIMARY KEY,
            case_citation TEXT,
            principle_name TEXT,
            principle_description TEXT,
            related_concepts TEXT
        )
    ''')
    
    # Add case_relationships table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS case_relationships (
            id INTEGER PRIMARY KEY,
            case1_citation TEXT,
            case2_citation TEXT,
            relationship_type TEXT,
            description TEXT
        )
    ''')
    
    conn.commit()
    conn.close()
    
    print("✅ Enhanced database with legal intelligence tables")

if __name__ == '__main__':
    # Test the legal intelligence system
    legal_intel = LegalIntelligence()
    
    test_queries = [
        "when courts can overturn labour dispute decisions",
        "workplace abuse and harassment",
        "unfair dismissal procedures",
        "constitutional rights to dignity"
    ]
    
    print("Testing Legal Search System")
    print("=" * 60)
    
    for query in test_queries:
        print(f"\n🔍 Query: '{query}'")
        principle, score = legal_intel.find_legal_principle(query)
        print(f"📋 Identified Principle: {principle} (Score: {score})")
        
        if principle:
            results, _ = legal_intel.smart_search(query)
            print(f"📚 Found {len(results)} relevant cases")
            
            for citation, title, court, summary in results[:3]:  # Show first 3
                print(f"   📄 {citation} - {title}")
    
    # Test case relationships
    print(f"\n🔗 Testing Case Relationships")
    related = legal_intel.find_related_cases('[2007] ZACC 22')
    print(f"📚 Found {len(related)} cases related to Sidumo case")
    
    # Enhance database
    enhance_database_with_legal_intelligence()