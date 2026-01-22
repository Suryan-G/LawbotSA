import sqlite3
import os
from datetime import datetime

def complete_diagnostic():
    """Complete diagnostic and fix for LawBot database issues"""
    
    print("🔍 LawBot SA - Complete Database Diagnostic")
    print("=" * 60)
    print(f"⏰ Current time: {datetime.now()}")
    print()
    
    # Step 1: Check if database file exists
    print("📁 STEP 1: Database File Check")
    if os.path.exists('lawbot.db'):
        size = os.path.getsize('lawbot.db')
        print(f"✅ lawbot.db exists ({size} bytes)")
    else:
        print("❌ lawbot.db does not exist!")
        print("💡 Solution: Run 'python app.py' first")
        return
    
    # Step 2: Check database connection
    print("\n🔗 STEP 2: Database Connection")
    try:
        conn = sqlite3.connect('lawbot.db')
        cursor = conn.cursor()
        print("✅ Database connection successful")
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return
    
    # Step 3: Check table structure
    print("\n📋 STEP 3: Table Structure")
    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"📊 Found {len(tables)} tables: {[t[0] for t in tables]}")
        
        if ('cases',) not in tables:
            print("❌ 'cases' table missing!")
            print("💡 Creating cases table...")
            
            cursor.execute('''
                CREATE TABLE cases (
                    id INTEGER PRIMARY KEY,
                    citation TEXT,
                    title TEXT,
                    court TEXT,
                    summary TEXT,
                    verified BOOLEAN DEFAULT FALSE,
                    source TEXT DEFAULT 'manual'
                )
            ''')
            conn.commit()
            print("✅ Created 'cases' table")
        else:
            print("✅ 'cases' table exists")
            
            # Check table schema
            cursor.execute("PRAGMA table_info(cases)")
            columns = cursor.fetchall()
            print("📋 Table columns:")
            for col in columns:
                print(f"   - {col[1]} ({col[2]})")
                
    except Exception as e:
        print(f"❌ Table check failed: {e}")
        return
    
    # Step 4: Check current data
    print("\n📊 STEP 4: Current Data")
    try:
        cursor.execute('SELECT COUNT(*) FROM cases')
        total_cases = cursor.fetchone()[0]
        print(f"📚 Total cases in database: {total_cases}")
        
        if total_cases > 0:
            cursor.execute('SELECT source, COUNT(*) FROM cases GROUP BY source')
            sources = cursor.fetchall()
            print("📈 Cases by source:")
            for source, count in sources:
                print(f"   - {source}: {count} cases")
            
            # Sample cases
            cursor.execute('SELECT citation, title FROM cases LIMIT 5')
            samples = cursor.fetchall()
            print("📝 Sample cases:")
            for citation, title in samples:
                print(f"   - {citation}: {title}")
        else:
            print("⚠️ No cases in database")
            
    except Exception as e:
        print(f"❌ Data check failed: {e}")
        return
    
    # Step 5: Test search functionality
    print("\n🔍 STEP 5: Search Test")
    test_queries = ['criminal', 'constitutional', 'Makwanyane', 'S v']
    
    for query in test_queries:
        try:
            cursor.execute('''
                SELECT COUNT(*) FROM cases 
                WHERE title LIKE ? OR summary LIKE ?
            ''', (f'%{query}%', f'%{query}%'))
            
            count = cursor.fetchone()[0]
            status = "✅" if count > 0 else "❌"
            print(f"   {status} '{query}': {count} matches")
            
        except Exception as e:
            print(f"   ❌ Search for '{query}' failed: {e}")
    
    conn.close()
    
    # Step 6: Recommendations
    print("\n💡 STEP 6: Recommendations")
    
    if total_cases == 0:
        print("🚨 PROBLEM: No cases in database")
        print("📋 SOLUTION:")
        print("   1. Make sure Flask app is running: python app.py")
        print("   2. In NEW terminal, run scraper: python case_scraper.py")
        print("   3. Should see: '✅ Saved 1000+ new cases to database'")
    
    elif total_cases < 100:
        print("⚠️  PROBLEM: Too few cases (probably only landmark cases)")
        print("📋 SOLUTION:")
        print("   1. Run scraper to add more: python case_scraper.py")
        print("   2. Should add 1000+ Constitutional Court cases")
    
    else:
        print("✅ Database looks good!")
        print("🔍 If search still not working, check your search function")
    
    print("\n🎯 NEXT STEPS:")
    print("   1. Fix any issues above")
    print("   2. Test: http://localhost:5000/database-stats")
    print("   3. Search for 'constitutional' - should find many cases")

if __name__ == '__main__':
    complete_diagnostic()