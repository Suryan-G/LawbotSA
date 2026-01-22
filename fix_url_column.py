import sqlite3
import os

def add_missing_url_column():
    """Add the missing 'url' column to the cases table"""
    
    print("🔧 Adding missing 'url' column to cases table...")
    
    if not os.path.exists('lawbot.db'):
        print("❌ Database file not found!")
        return
    
    conn = sqlite3.connect('lawbot.db')
    cursor = conn.cursor()
    
    try:
        # Check if url column already exists
        cursor.execute("PRAGMA table_info(cases)")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]
        
        if 'url' in column_names:
            print("✅ URL column already exists!")
        else:
            # Add the missing url column
            cursor.execute('ALTER TABLE cases ADD COLUMN url TEXT')
            print("✅ Added 'url' column to cases table")
        
        # Verify the addition
        cursor.execute("PRAGMA table_info(cases)")
        columns = cursor.fetchall()
        
        print("📋 Current table schema:")
        for col in columns:
            print(f"   {col[1]} ({col[2]})")
        
        conn.commit()
        print("\n🎉 Database schema updated successfully!")
        
    except Exception as e:
        print(f"❌ Error adding column: {e}")
        
    finally:
        conn.close()

def re_run_scraper_save():
    """Re-run the scraper save process with the fixed database"""
    
    print("\n🔄 Now re-running your scraper should work!")
    print("💡 Your scraper already found 1006 cases - just need to save them")
    print("🚀 Run: python enhanced_scraper.py")
    print("✅ Should now see: 'Saved: 1006 new cases'")

if __name__ == '__main__':
    add_missing_url_column()
    re_run_scraper_save()