#!/usr/bin/env python3
"""
SAFLII Scraper Runner - Easy interface to run enhanced scraping
Works with your existing Flask app and database
"""

import sys
import time
from datetime import datetime
import argparse

def check_database():
    """Check current database status"""
    try:
        import sqlite3
        conn = sqlite3.connect('lawbot.db')
        cursor = conn.cursor()
        
        # Get total cases
        cursor.execute('SELECT COUNT(*) FROM cases')
        total_cases = cursor.fetchone()[0]
        
        # Get cases by court
        cursor.execute('''
            SELECT court, COUNT(*) as count 
            FROM cases 
            GROUP BY court 
            ORDER BY count DESC
        ''')
        by_court = cursor.fetchall()
        
        # Get recent additions
        cursor.execute('''
            SELECT DATE(created_at) as date, COUNT(*) as count 
            FROM cases 
            WHERE created_at >= datetime('now', '-7 days')
            GROUP BY DATE(created_at) 
            ORDER BY date DESC
        ''')
        recent = cursor.fetchall()
        
        conn.close()
        
        print(f"\n📊 CURRENT DATABASE STATUS")
        print("="*50)
        print(f"📚 Total Cases: {total_cases:,}")
        
        if by_court:
            print(f"\n🏛️ Cases by Court (Top 10):")
            for court, count in by_court[:10]:
                print(f"   {court}: {count:,}")
        
        if recent:
            print(f"\n📈 Recent Additions:")
            for date, count in recent:
                print(f"   {date}: {count:,}")
        
        print("="*50)
        return total_cases
        
    except Exception as e:
        print(f"❌ Database check failed: {e}")
        return 0

def run_demo():
    """Run quick demo"""
    print("\n🚀 STARTING QUICK DEMO")
    print("="*40)
    print("This will scrape Constitutional Court cases from 2022-2024")
    print("Expected: ~100 cases in 2-3 minutes")
    
    confirm = input("Continue? (y/n): ")
    if confirm.lower() not in ['y', 'yes']:
        print("Demo cancelled")
        return
    
    try:
        # FIXED: Import from case_scraper instead of enhanced_saflii_scraper
        from case_scraper import quick_demo
        
        start_time = time.time()
        cases = quick_demo()
        end_time = time.time()
        
        duration = end_time - start_time
        print(f"\n✅ Demo completed in {duration:.1f} seconds")
        print(f"📚 Cases collected: {len(cases) if cases else 0}")
        
        # Show updated database status
        check_database()
        
    except ImportError:
        print("❌ Could not import case scraper")
        print("Make sure case_scraper.py is in the same directory")
    except Exception as e:
        print(f"❌ Demo failed: {e}")

def run_priority_scraping():
    """Run priority-based scraping"""
    print("\n🎯 PRIORITY SCRAPING")
    print("="*40)
    print("Priority levels:")
    print("1 = Constitutional Court only (~965 cases)")
    print("2 = + Appeal Courts (~10,500 cases)")
    print("3 = + Major High Courts (~45,000 cases)")
    print("4 = + Regional Courts (~60,000 cases)")
    print("5 = All Courts (~70,000+ cases)")
    
    try:
        priority = int(input("Enter priority level (1-5): "))
        if priority < 1 or priority > 5:
            print("❌ Invalid priority level")
            return
    except ValueError:
        print("❌ Invalid input")
        return
    
    estimated_cases = {1: 965, 2: 10500, 3: 45000, 4: 60000, 5: 70000}
    estimated_time = {1: 5, 2: 30, 3: 120, 4: 240, 5: 360}  # minutes
    
    print(f"\n📊 Priority {priority} Scraping:")
    print(f"   Estimated cases: {estimated_cases[priority]:,}")
    print(f"   Estimated time: {estimated_time[priority]} minutes")
    
    confirm = input("Continue? (y/n): ")
    if confirm.lower() not in ['y', 'yes']:
        print("Scraping cancelled")
        return
    
    try:
        # FIXED: Import from case_scraper instead of enhanced_saflii_scraper
        from case_scraper import scrape_priority_courts
        
        start_time = time.time()
        print(f"\n⏰ Started at: {datetime.now().strftime('%H:%M:%S')}")
        
        cases = scrape_priority_courts(priority)
        
        end_time = time.time()
        duration = (end_time - start_time) / 60  # Convert to minutes
        
        print(f"\n✅ Priority {priority} scraping completed in {duration:.1f} minutes")
        print(f"📚 Cases collected: {len(cases) if cases else 0}")
        
        # Show updated database status
        check_database()
        
    except ImportError:
        print("❌ Could not import case scraper")
        print("Make sure case_scraper.py is in the same directory")
    except Exception as e:
        print(f"❌ Scraping failed: {e}")

def run_targeted_scraping():
    """Run targeted scraping for specific courts"""
    print("\n🎯 TARGETED SCRAPING")
    print("="*40)
    print("Available court codes:")
    print("ZACC = Constitutional Court")
    print("ZASCA = Supreme Court of Appeal")
    print("ZAGPJHC = Gauteng High Court (JHB)")
    print("ZAGPPHC = Gauteng High Court (PTA)")
    print("ZAWCHC = Western Cape High Court")
    print("ZALCJHB = Labour Court (JHB)")
    print("... and more")
    
    courts_input = input("\nEnter court codes (comma-separated, e.g., ZACC,ZASCA): ")
    if not courts_input:
        print("❌ No courts specified")
        return
    
    court_codes = [c.strip().upper() for c in courts_input.split(',')]
    
    try:
        start_year = int(input("Start year (e.g., 2020): ") or "2020")
        end_year = int(input("End year (e.g., 2024): ") or "2024")
    except ValueError:
        print("❌ Invalid year format")
        return
    
    print(f"\n📊 Targeted Scraping:")
    print(f"   Courts: {', '.join(court_codes)}")
    print(f"   Years: {start_year}-{end_year}")
    
    confirm = input("Continue? (y/n): ")
    if confirm.lower() not in ['y', 'yes']:
        print("Scraping cancelled")
        return
    
    try:
        # FIXED: Import from case_scraper instead of enhanced_saflii_scraper
        from case_scraper import scrape_specific_courts
        
        start_time = time.time()
        cases = scrape_specific_courts(court_codes, start_year, end_year)
        end_time = time.time()
        
        duration = (end_time - start_time) / 60
        print(f"\n✅ Targeted scraping completed in {duration:.1f} minutes")
        print(f"📚 Cases collected: {len(cases) if cases else 0}")
        
        # Show updated database status
        check_database()
        
    except ImportError:
        print("❌ Could not import case scraper")
        print("Make sure case_scraper.py is in the same directory")
    except Exception as e:
        print(f"❌ Scraping failed: {e}")

def start_flask_app():
    """Start the Flask app with current database"""
    print("\n🌐 STARTING LAWBOT SA WEB APPLICATION")
    print("="*50)
    
    # Check database first
    total_cases = check_database()
    
    if total_cases == 0:
        print("\n⚠️ Database is empty!")
        print("💡 Run scraping first to populate with cases")
        choice = input("Start anyway? (y/n): ")
        if choice.lower() not in ['y', 'yes']:
            return
    
    try:
        print(f"\n🚀 Starting Flask application...")
        print(f"🌐 Will be available at: http://localhost:5000")
        print(f"🛑 Press Ctrl+C to stop")
        
        # Import and run your existing app
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
        
    except ImportError:
        print("❌ Could not import Flask app")
        print("Make sure app.py is in the same directory")
    except KeyboardInterrupt:
        print("\n👋 Flask app stopped")
    except Exception as e:
        print(f"❌ Flask app failed: {e}")

def main():
    """Main interactive interface"""
    print("⚖️" + "="*60)
    print("      LAWBOT SA - SAFLII SCRAPER & WEB APP")
    print("      Build Your Comprehensive Legal Database")
    print("="*62)
    
    # Check current status
    check_database()
    
    while True:
        print("\n🎛️ MAIN MENU")
        print("="*30)
        print("1. 🚀 Quick Demo (2-3 minutes)")
        print("2. 🎯 Priority Scraping (Choose level)")
        print("3. 🏛️ Targeted Scraping (Choose courts)")
        print("4. 📊 Check Database Status")
        print("5. 🌐 Start Web Application")
        print("6. ❌ Exit")
        
        try:
            choice = input("\nEnter choice (1-6): ").strip()
            
            if choice == '1':
                run_demo()
            elif choice == '2':
                run_priority_scraping()
            elif choice == '3':
                run_targeted_scraping()
            elif choice == '4':
                check_database()
            elif choice == '5':
                start_flask_app()
            elif choice == '6':
                print("👋 Goodbye!")
                break
            else:
                print("❌ Invalid choice")
                
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")

def command_line_interface():
    """Command line interface for automated usage"""
    parser = argparse.ArgumentParser(description='LawBot SA SAFLII Scraper')
    
    parser.add_argument('--demo', action='store_true', help='Run quick demo')
    parser.add_argument('--priority', type=int, choices=[1,2,3,4,5], help='Run priority scraping')
    parser.add_argument('--courts', type=str, help='Comma-separated court codes')
    parser.add_argument('--start-year', type=int, default=2020, help='Start year')
    parser.add_argument('--end-year', type=int, default=2024, help='End year')
    parser.add_argument('--status', action='store_true', help='Check database status')
    parser.add_argument('--web', action='store_true', help='Start web application')
    
    args = parser.parse_args()
    
    if args.demo:
        run_demo()
    elif args.priority:
        try:
            # FIXED: Import from case_scraper instead of enhanced_saflii_scraper
            from case_scraper import scrape_priority_courts
            scrape_priority_courts(args.priority)
        except ImportError:
            print("❌ Could not import case scraper")
            print("Make sure case_scraper.py is in the same directory")
    elif args.courts:
        court_codes = [c.strip().upper() for c in args.courts.split(',')]
        try:
            # FIXED: Import from case_scraper instead of enhanced_saflii_scraper
            from case_scraper import scrape_specific_courts
            scrape_specific_courts(court_codes, args.start_year, args.end_year)
        except ImportError:
            print("❌ Could not import case scraper")
            print("Make sure case_scraper.py is in the same directory")
    elif args.status:
        check_database()
    elif args.web:
        start_flask_app()
    else:
        # No command line args - run interactive mode
        main()

if __name__ == '__main__':
    if len(sys.argv) > 1:
        command_line_interface()
    else:
        main()