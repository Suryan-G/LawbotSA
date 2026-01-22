import sqlite3
import re

def add_synopsis_descriptions():
    """Add clear, plain-English synopsis descriptions to cases"""
    
    # Sample synopsis patterns for different types of cases
    synopsis_templates = {
        # Famous Constitutional Cases
        'S v Makwanyane': 'Contains information about how the Constitutional Court abolished the death penalty in South Africa, establishing that capital punishment violates the right to life and human dignity.',
        
        'Carmichele v Minister': 'Contains information about how a victim successfully sued the government for police negligence, establishing state liability when police fail to protect citizens from known dangers.',
        
        'Government of RSA v Grootboom': 'Contains information about how the Constitutional Court ruled on housing rights, requiring the government to provide reasonable measures for access to adequate housing.',
        
        'Sidumo.*Rustenburg': 'Contains information about how the Constitutional Court established standards for reviewing CCMA arbitration awards, clarifying when courts can overturn labour dispute decisions.',
        
        # Criminal Law Patterns
        'S v.*': {
            'death': 'Contains information about criminal sentencing and constitutional challenges to capital punishment procedures.',
            'sentence': 'Contains information about criminal sentencing principles and constitutional requirements for fair punishment.',
            'evidence': 'Contains information about criminal evidence procedures and constitutional rights of accused persons.',
            'bail': 'Contains information about bail applications and the constitutional right to freedom before trial.',
            'procedure': 'Contains information about criminal court procedures and fair trial rights under the Constitution.',
            'appeal': 'Contains information about criminal appeals and constitutional review of court decisions.',
            'conviction': 'Contains information about criminal convictions and constitutional safeguards in the justice system.',
            'default': 'Contains information about criminal law proceedings and constitutional rights of accused persons.'
        },
        
        # Constitutional Law Patterns  
        'constitutional': {
            'rights': 'Contains information about fundamental constitutional rights and their interpretation by the courts.',
            'freedom': 'Contains information about constitutional freedoms and limitations on government power.',
            'equality': 'Contains information about constitutional equality rights and anti-discrimination measures.',
            'dignity': 'Contains information about human dignity as a foundational constitutional value.',
            'privacy': 'Contains information about constitutional privacy rights and protection from government intrusion.',
            'default': 'Contains information about constitutional law principles and their application in practice.'
        },
        
        # Labour Law Patterns
        'labour|employment|dismissal|ccma': {
            'dismissal': 'Contains information about employment termination procedures and protection against unfair dismissal.',
            'ccma': 'Contains information about CCMA arbitration processes and labour dispute resolution mechanisms.',
            'unfair': 'Contains information about unfair labour practices and employee protection rights.',
            'workplace': 'Contains information about workplace rights and employment relationship regulations.',
            'union': 'Contains information about trade union rights and collective bargaining procedures.',
            'default': 'Contains information about employment law and worker protection under South African labour legislation.'
        },
        
        # Commercial Law Patterns
        'contract|commercial|business': {
            'contract': 'Contains information about commercial contracts, their interpretation and enforcement in business disputes.',
            'breach': 'Contains information about breach of contract and available legal remedies for commercial disputes.',
            'commercial': 'Contains information about commercial law principles and business transaction regulations.',
            'agreement': 'Contains information about commercial agreements and their legal validity and enforcement.',
            'default': 'Contains information about commercial law and business dispute resolution.'
        }
    }
    
    conn = sqlite3.connect('lawbot.db')
    cursor = conn.cursor()
    
    # Get all cases that need synopsis updates
    cursor.execute('SELECT id, citation, title, summary FROM cases')
    cases = cursor.fetchall()
    
    updated_count = 0
    
    for case_id, citation, title, current_summary in cases:
        new_synopsis = None
        case_text = (title + ' ' + current_summary).lower()
        
        # Check for specific famous cases first
        for pattern, synopsis in synopsis_templates.items():
            if isinstance(synopsis, str) and re.search(pattern.lower(), case_text):
                new_synopsis = synopsis
                break
        
        # If not found, check pattern-based templates
        if not new_synopsis:
            for pattern, sub_templates in synopsis_templates.items():
                if isinstance(sub_templates, dict) and re.search(pattern, case_text):
                    # Find best matching sub-template
                    for keyword, synopsis in sub_templates.items():
                        if keyword == 'default':
                            continue
                        if keyword in case_text:
                            new_synopsis = synopsis
                            break
                    
                    # Use default if no specific keyword found
                    if not new_synopsis:
                        new_synopsis = sub_templates.get('default', current_summary)
                    break
        
        # If still no synopsis found, create a generic one
        if not new_synopsis:
            if 'S v' in title:
                new_synopsis = f'Contains information about the criminal case {title} and constitutional law principles applied in criminal proceedings.'
            elif 'constitutional' in case_text:
                new_synopsis = f'Contains information about constitutional law principles established in {title}.'
            else:
                new_synopsis = f'Contains information about the legal principles and court decisions in {title}.'
        
        # Update the case synopsis
        cursor.execute('''
            UPDATE cases 
            SET summary = ? 
            WHERE id = ?
        ''', (new_synopsis, case_id))
        
        updated_count += 1
    
    conn.commit()
    conn.close()
    
    return updated_count

def preview_synopsis_changes():
    """Preview what the synopsis changes will look like"""
    conn = sqlite3.connect('lawbot.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT citation, title, summary FROM cases LIMIT 10')
    cases = cursor.fetchall()
    
    print("📝 Preview of Current Cases:")
    print("=" * 80)
    
    for citation, title, summary in cases:
        print(f"\n{citation} - {title}")
        print(f"Synopsis: {summary}")
    
    conn.close()

if __name__ == '__main__':
    print("🔍 Previewing current case descriptions...")
    preview_synopsis_changes()
    
    print(f"\n{'='*80}")
    response = input("Do you want to update all case descriptions with proper synopses? (y/n): ")
    
    if response.lower() == 'y':
        updated_count = add_synopsis_descriptions()
        print(f"\n✅ Successfully updated {updated_count} cases with proper synopsis descriptions!")
        print("🎯 Now each case has a clear 'Contains information about...' description")
        
        print(f"\n📝 Preview of updated cases:")
        preview_synopsis_changes()
    else:
        print("❌ No changes made.")