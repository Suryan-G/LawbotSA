import requests
from bs4 import BeautifulSoup
import sqlite3
import time
import re
from datetime import datetime
import random
from urllib.parse import urljoin, quote
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SAFLIIScraper:
    def __init__(self):
        self.base_url = "http://www.saflii.org"
        self.session = requests.Session()
        
        # Enhanced headers to appear more like a real browser
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # ALL SAFLII COURTS - Enhanced from your original
        self.courts = {
            # Priority 1: Constitutional Court (your original)
            'ZACC': {
                'name': 'Constitutional Court',
                'years': (1995, 2024),
                'priority': 1,
                'estimated_cases': 965
            },
            
            # Priority 2: Appeal Courts
            'ZASCA': {
                'name': 'Supreme Court of Appeal',
                'years': (1984, 2024),
                'priority': 2,
                'estimated_cases': 8000
            },
            'ZALAC': {
                'name': 'Labour Appeal Court',
                'years': (1996, 2024),
                'priority': 2,
                'estimated_cases': 1500
            },
            
            # Priority 3: Major High Courts & Labour Courts
            'ZAGPJHC': {
                'name': 'Gauteng High Court (Johannesburg)',
                'years': (1996, 2024),
                'priority': 3,
                'estimated_cases': 12000
            },
            'ZAGPPHC': {
                'name': 'Gauteng High Court (Pretoria)',
                'years': (1996, 2024),
                'priority': 3,
                'estimated_cases': 8000
            },
            'ZAWCHC': {
                'name': 'Western Cape High Court',
                'years': (1996, 2024),
                'priority': 3,
                'estimated_cases': 7000
            },
            'ZALCJHB': {
                'name': 'Labour Court (Johannesburg)',
                'years': (1996, 2024),
                'priority': 3,
                'estimated_cases': 8000
            },
            
            # Priority 4: Regional High Courts
            'ZAKZPHC': {
                'name': 'KwaZulu-Natal High Court (Pietermaritzburg)',
                'years': (1996, 2024),
                'priority': 4,
                'estimated_cases': 3000
            },
            'ZAKZDHC': {
                'name': 'KwaZulu-Natal High Court (Durban)',
                'years': (1996, 2024),
                'priority': 4,
                'estimated_cases': 4000
            },
            'ZALCCT': {
                'name': 'Labour Court (Cape Town)',
                'years': (1996, 2024),
                'priority': 4,
                'estimated_cases': 3000
            },
            'ZALCDB': {
                'name': 'Labour Court (Durban)',
                'years': (1996, 2024),
                'priority': 4,
                'estimated_cases': 2000
            },
            
            # Priority 5: Other High Courts
            'ZAECGHC': {
                'name': 'Eastern Cape High Court (Grahamstown)',
                'years': (1996, 2024),
                'priority': 5,
                'estimated_cases': 2000
            },
            'ZAECPEHC': {
                'name': 'Eastern Cape High Court (Port Elizabeth)',
                'years': (1996, 2024),
                'priority': 5,
                'estimated_cases': 1500
            },
            'ZAFSHC': {
                'name': 'Free State High Court',
                'years': (1996, 2024),
                'priority': 5,
                'estimated_cases': 1200
            },
            'ZANWHC': {
                'name': 'North West High Court',
                'years': (1996, 2024),
                'priority': 5,
                'estimated_cases': 800
            },
            'ZALMPPHC': {
                'name': 'Limpopo High Court',
                'years': (1996, 2024),
                'priority': 5,
                'estimated_cases': 1000
            },
            'ZAMPHC': {
                'name': 'Mpumalanga High Court',
                'years': (1996, 2024),
                'priority': 5,
                'estimated_cases': 800
            },
            'ZANCHC': {
                'name': 'Northern Cape High Court',
                'years': (1996, 2024),
                'priority': 5,
                'estimated_cases': 600
            }
        }
        
        # Retry configuration (keeping your original settings)
        self.max_retries = 3
        self.base_delay = 3  # Base delay between requests
        self.max_delay = 30  # Maximum delay for backoff
        
        # Statistics tracking
        self.stats = {
            'courts_processed': 0,
            'years_processed': 0,
            'cases_found': 0,
            'requests_made': 0,
            'errors': 0
        }

    def scrape_constitutional_court_robust(self, start_year=1995, end_year=2024):
        """Enhanced scraping with robust error handling and recovery - KEEPING YOUR ORIGINAL METHOD"""
        print("🏛️ Scraping Constitutional Court (Original Method)")
        print("💡 TIP: Use scrape_multiple_courts() for ALL courts")
        
        all_cases = []
        failed_years = []
        
        for year in range(start_year, end_year + 1):
            print(f"🔍 Scraping Constitutional Court {year}...")
            
            success = False
            for attempt in range(self.max_retries):
                try:
                    # Progressive delay with jitter
                    delay = self.base_delay + (attempt * 2) + random.uniform(0, 2)
                    print(f"   ⏱️ Waiting {delay:.1f} seconds before request...")
                    time.sleep(delay)
                    
                    # Make request with timeout
                    url = f"{self.base_url}/za/cases/ZACC/{year}/"
                    response = self.session.get(url, timeout=15)
                    
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')
                        year_cases = self._extract_cases_from_page(soup, year, 'ZACC')
                        
                        if year_cases:
                            all_cases.extend(year_cases)
                            print(f"   ✅ Found {len(year_cases)} cases for {year}")
                            success = True
                            break
                        else:
                            print(f"   ⚠️ No cases found for {year} (attempt {attempt + 1})")
                    
                    elif response.status_code == 429:
                        # Rate limited - wait longer
                        wait_time = min(self.max_delay, self.base_delay * (2 ** attempt))
                        print(f"   🚫 Rate limited. Waiting {wait_time} seconds...")
                        time.sleep(wait_time)
                    
                    else:
                        print(f"   ❌ HTTP {response.status_code} for {year}")
                        
                except requests.exceptions.ConnectionError as e:
                    print(f"   🔌 Connection error for {year} (attempt {attempt + 1}): {e}")
                    if attempt < self.max_retries - 1:
                        wait_time = min(self.max_delay, self.base_delay * (2 ** attempt))
                        print(f"   ⏳ Retrying in {wait_time} seconds...")
                        time.sleep(wait_time)
                
                except requests.exceptions.Timeout as e:
                    print(f"   ⏰ Timeout for {year} (attempt {attempt + 1})")
                    if attempt < self.max_retries - 1:
                        time.sleep(self.base_delay * (attempt + 1))
                
                except Exception as e:
                    print(f"   ❌ Unexpected error for {year}: {e}")
                    break
            
            if not success:
                failed_years.append(year)
                print(f"   💥 Failed to scrape {year} after {self.max_retries} attempts")
        
        # Report results
        print(f"\n📊 SCRAPING SUMMARY:")
        print(f"   ✅ Successfully scraped: {len(range(start_year, end_year + 1)) - len(failed_years)} years")
        print(f"   ❌ Failed years: {failed_years}")
        print(f"   📚 Total cases found: {len(all_cases)}")
        
        return all_cases, failed_years

    def scrape_multiple_courts(self, priority_limit=3, court_codes=None, start_year=None, end_year=None):
        """NEW: Scrape multiple courts by priority or specific court codes"""
        
        if court_codes:
            # Specific courts requested
            target_courts = {code: self.courts[code] for code in court_codes if code in self.courts}
            print(f"🎯 Scraping Specific Courts: {', '.join(court_codes)}")
        else:
            # Priority-based scraping
            target_courts = {
                code: details for code, details in self.courts.items() 
                if details['priority'] <= priority_limit
            }
            print(f"🏛️ Scraping Priority {priority_limit} Courts")
        
        print("="*60)
        print(f"📊 Target courts: {len(target_courts)}")
        
        # Calculate estimates
        total_estimated = sum(court['estimated_cases'] for court in target_courts.values())
        print(f"📚 Estimated total cases: {total_estimated:,}")
        
        # Sort by priority
        sorted_courts = sorted(target_courts.items(), key=lambda x: x[1]['priority'])
        
        all_cases = []
        failed_attempts = []
        
        for court_code, court_info in sorted_courts:
            print(f"\n🏛️ Processing {court_info['name']} ({court_code})")
            print(f"   Priority: {court_info['priority']} | Estimated: {court_info['estimated_cases']:,} cases")
            
            # Use custom year range or court's default
            court_start = start_year or court_info['years'][0]
            court_end = end_year or court_info['years'][1]
            
            court_cases, court_failures = self._scrape_court_all_years(
                court_code, court_start, court_end
            )
            
            all_cases.extend(court_cases)
            failed_attempts.extend([(court_code, year, error) for year, error in court_failures])
            
            self.stats['courts_processed'] += 1
            
            print(f"   ✅ Collected: {len(court_cases)} cases")
            if court_failures:
                print(f"   ❌ Failed years: {len(court_failures)}")
            
            # Brief pause between courts to be respectful
            time.sleep(2)
        
        # Final summary
        print(f"\n🎉 MULTI-COURT SCRAPING COMPLETE")
        print("="*50)
        print(f"📊 Statistics:")
        print(f"   🏛️ Courts processed: {self.stats['courts_processed']}")
        print(f"   📅 Years processed: {self.stats['years_processed']}")
        print(f"   📚 Total cases found: {len(all_cases):,}")
        print(f"   🌐 HTTP requests made: {self.stats['requests_made']}")
        print(f"   ❌ Total errors: {len(failed_attempts)}")
        
        if failed_attempts:
            print(f"\n⚠️ Failed attempts: {len(failed_attempts)}")
            # Show first few failures
            for court, year, error in failed_attempts[:5]:
                print(f"   {court} {year}: {error}")
            if len(failed_attempts) > 5:
                print(f"   ... and {len(failed_attempts) - 5} more")
        
        return all_cases, failed_attempts

    def _scrape_court_all_years(self, court_code, start_year, end_year):
        """NEW: Scrape all years for a specific court"""
        court_cases = []
        failed_years = []
        
        for year in range(start_year, end_year + 1):
            try:
                year_cases = self._scrape_court_year_enhanced(court_code, year)
                if year_cases:
                    court_cases.extend(year_cases)
                    print(f"      {year}: {len(year_cases)} cases")
                else:
                    print(f"      {year}: No cases")
                    
                self.stats['years_processed'] += 1
                
            except Exception as e:
                failed_years.append((year, str(e)))
                self.stats['errors'] += 1
                print(f"      {year}: ERROR - {e}")
        
        return court_cases, failed_years

    def _scrape_court_year_enhanced(self, court_code, year):
        """NEW: Enhanced court year scraping with better error handling"""
        url = f"{self.base_url}/za/cases/{court_code}/{year}/"
        
        success = False
        year_cases = []
        
        for attempt in range(self.max_retries):
            try:
                # Progressive delay with jitter
                if attempt > 0:
                    delay = self.base_delay + (attempt * 2) + random.uniform(0, 2)
                    time.sleep(delay)
                
                # Make request with timeout
                response = self.session.get(url, timeout=15)
                self.stats['requests_made'] += 1
                
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    year_cases = self._extract_cases_from_page(soup, year, court_code)
                    success = True
                    break
                    
                elif response.status_code == 429:
                    # Rate limited - wait longer
                    wait_time = min(self.max_delay, self.base_delay * (2 ** attempt))
                    time.sleep(wait_time)
                    
                elif response.status_code == 404:
                    # No cases for this year - not an error
                    success = True
                    break
                    
                else:
                    continue  # Try again
                    
            except requests.exceptions.ConnectionError:
                if attempt < self.max_retries - 1:
                    wait_time = min(self.max_delay, self.base_delay * (2 ** attempt))
                    time.sleep(wait_time)
                    
            except requests.exceptions.Timeout:
                if attempt < self.max_retries - 1:
                    time.sleep(self.base_delay * (attempt + 1))
                    
            except Exception as e:
                raise e  # Re-raise unexpected errors
        
        if not success:
            raise Exception(f"Failed after {self.max_retries} attempts")
        
        self.stats['cases_found'] += len(year_cases)
        return year_cases

    def _extract_cases_from_page(self, soup, year, court_code):
        """Enhanced case extraction with plain English summaries"""
        cases = []
        
        # Multiple selectors to find case links (keeping your approach)
        selectors = [
            'a[href*=".html"]',  # Standard HTML links
            'a[href*="/za/cases/"]',  # SAFLII case links
            'td a[href*=".html"]',  # Table cell links
        ]
        
        case_links = []
        for selector in selectors:
            links = soup.select(selector)
            case_links.extend(links)
        
        # Remove duplicates (keeping your approach)
        seen_hrefs = set()
        unique_links = []
        for link in case_links:
            href = link.get('href')
            if href and href not in seen_hrefs:
                seen_hrefs.add(href)
                unique_links.append(link)
        
        for link in unique_links:
            try:
                href = link.get('href')
                
                # Extract case number from URL (keeping your approach)
                case_num_match = re.search(r'/(\d+)\.html', href)
                if not case_num_match:
                    continue
                
                case_num = case_num_match.group(1)
                citation = f"[{year}] Z{court_code} {case_num}"
                
                # Get case title from link text (keeping your approach)
                title = link.get_text(strip=True)
                
                # Skip if title is too short or generic (keeping your validation)
                if not title or len(title) < 10 or title.lower() in ['html', 'pdf', 'judgment']:
                    continue
                
                # Clean up title (keeping your approach)
                title = re.sub(r'\s+', ' ', title)  # Normalize whitespace
                title = title.strip()
                
                # Enhanced summary based on court type
                court_name = self.courts[court_code]['name']
                
                # Create plain English summary for non-lawyers
                summary = self._create_plain_english_summary(title, court_name, year)
                
                cases.append({
                    'citation': citation,
                    'title': title,
                    'court': court_name,
                    'summary': summary,
                    'year': year,
                    'url': urljoin(self.base_url, href) if not href.startswith('http') else href,
                    'source': f'saflii_{court_code.lower()}'
                })
                
            except Exception as e:
                logger.warning(f"Error parsing case link: {e}")
                continue
        
        return cases

    def _create_plain_english_summary(self, title, court, year):
        """Create user-friendly summary for non-lawyers"""
        title_lower = title.lower()
        
        # Labour Law Cases
        if any(term in title_lower for term in ['ccma', 'dismissal', 'employment', 'labour', 'workplace', 'union']):
            if 'ccma' in title_lower:
                return f"This is a {year} workplace dispute case involving the CCMA (workplace dispute resolution body). It could help with understanding employee rights, dismissal procedures, or workplace disputes."
            elif 'dismissal' in title_lower:
                return f"This {year} case deals with employee dismissal. It could help understand when firing an employee is fair or unfair, and what procedures employers must follow."
            elif 'discrimination' in title_lower:
                return f"This {year} case involves workplace discrimination. It could help understand what constitutes unfair treatment at work and employee rights."
            else:
                return f"This is a {year} workplace dispute case. It deals with employment issues like firing, workplace rights, or disputes between workers and employers."
        
        # Constitutional Law Cases
        elif any(term in title_lower for term in ['constitutional', 'rights', 'dignity', 'equality', 'freedom']):
            if 'dignity' in title_lower:
                return f"This {year} Constitutional Court case deals with human dignity - the basic right to be treated with respect and worth. It could help understand fundamental human rights in South Africa."
            elif 'equality' in title_lower:
                return f"This {year} case deals with equal treatment. It could help understand rights to fair treatment regardless of race, gender, or other factors."
            elif 'privacy' in title_lower:
                return f"This {year} Constitutional Court case deals with privacy rights. It could help understand when personal information can be accessed or used."
            else:
                return f"This is a {year} Constitutional Court case dealing with fundamental rights guaranteed by South Africa's Constitution. It could help understand basic human rights and freedoms."
        
        # Commercial Law Cases
        elif any(term in title_lower for term in ['contract', 'commercial', 'business', 'company', 'corporate']):
            if 'contract' in title_lower:
                return f"This {year} case deals with business contracts and agreements. It could help understand what happens when business agreements are broken or disputed."
            elif 'company' in title_lower or 'corporate' in title_lower:
                return f"This {year} case involves company law and business operations. It could help understand how businesses should be run and directors' responsibilities."
            else:
                return f"This is a {year} business law case. It deals with commercial disputes, contracts, or company operations that could affect business owners and entrepreneurs."
        
        # Criminal Law Cases
        elif any(term in title_lower for term in ['criminal', 's v', 'state v', 'sentence', 'conviction']):
            if 'sentence' in title_lower or 'sentencing' in title_lower:
                return f"This {year} criminal case deals with punishment after someone is found guilty. It could help understand how courts decide on appropriate sentences."
            elif 'evidence' in title_lower:
                return f"This {year} criminal case deals with evidence and proof in criminal trials. It could help understand what evidence can be used in court."
            else:
                return f"This is a {year} criminal law case. It deals with crimes, criminal procedures, or the rights of accused persons in the justice system."
        
        # General Cases
        else:
            return f"This is a {year} legal case from the {court}. It deals with legal principles that could be relevant to understanding South African law and legal procedures."

    def _extract_practice_keywords(self, title):
        """NEW: Extract practice area keywords from title for better categorization"""
        keywords = []
        title_lower = title.lower()
        
        # Keywords for different practice areas
        keyword_map = {
            'labour': ['dismissal', 'employment', 'ccma', 'labour', 'workplace', 'union', 'strike'],
            'constitutional': ['constitutional', 'rights', 'freedom', 'dignity', 'equality', 'bill of rights'],
            'criminal': ['criminal', 'sentence', 'conviction', 'accused', 'state v', 's v'],
            'commercial': ['contract', 'commercial', 'business', 'company', 'agreement', 'breach'],
            'family': ['divorce', 'custody', 'maintenance', 'family', 'matrimonial', 'children'],
            'administrative': ['administrative', 'government', 'municipal', 'review', 'minister']
        }
        
        for area, area_keywords in keyword_map.items():
            for keyword in area_keywords:
                if keyword in title_lower:
                    keywords.append(area)
                    break  # Only add each area once
        
        return keywords

    def _get_court_name(self, court_code):
        """Get full court name from code - ENHANCED from your original"""
        return self.courts.get(court_code, {}).get('name', f'{court_code} Court')
    
    def save_cases_to_db(self, cases):
        """Save cases to database with enhanced error handling - KEEPING YOUR ORIGINAL STRUCTURE"""
        conn = sqlite3.connect('lawbot.db')
        cursor = conn.cursor()
        
        # Ensure table exists (keeping your original schema but adding practice_area)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cases (
                id INTEGER PRIMARY KEY,
                citation TEXT UNIQUE,
                title TEXT,
                court TEXT,
                summary TEXT,
                verified BOOLEAN DEFAULT TRUE,
                source TEXT,
                year INTEGER,
                url TEXT,
                practice_area TEXT,
                parallel_citations TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        saved_count = 0
        duplicate_count = 0
        error_count = 0
        
        for case in cases:
            try:
                # Auto-categorize practice area
                practice_area = self._categorize_case(case['title'], case.get('summary', ''))
                
                cursor.execute('''
                    INSERT OR IGNORE INTO cases 
                    (citation, title, court, summary, verified, source, year, url, practice_area)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    case['citation'],
                    case['title'],
                    case['court'],
                    case.get('summary', case['title']),
                    True,
                    case['source'],
                    case['year'],
                    case['url'],
                    practice_area
                ))
                
                if cursor.rowcount > 0:
                    saved_count += 1
                else:
                    duplicate_count += 1
                    
            except Exception as e:
                error_count += 1
                logger.error(f"Error saving case {case.get('citation', 'unknown')}: {e}")
        
        conn.commit()
        conn.close()
        
        print(f"\n💾 DATABASE SAVE RESULTS:")
        print(f"   ✅ Saved: {saved_count} new cases")
        print(f"   🔄 Duplicates skipped: {duplicate_count}")
        print(f"   ❌ Errors: {error_count}")
        print(f"   📝 All summaries now in plain English for non-lawyers!")
        
        return saved_count

    def _categorize_case(self, title, summary):
        """NEW: Simple practice area categorization"""
        text = (title + ' ' + summary).lower()
        
        # Practice area detection
        if any(word in text for word in ['dismissal', 'employment', 'ccma', 'labour', 'workplace']):
            return 'Labour Law'
        elif any(word in text for word in ['constitutional', 'rights', 'dignity', 'freedom']):
            return 'Constitutional Law'
        elif any(word in text for word in ['criminal', 'sentence', 'conviction', 'accused', 's v']):
            return 'Criminal Law'
        elif any(word in text for word in ['contract', 'commercial', 'business', 'company']):
            return 'Commercial Law'
        elif any(word in text for word in ['divorce', 'custody', 'maintenance', 'family']):
            return 'Family Law'
        elif any(word in text for word in ['administrative', 'government', 'municipal']):
            return 'Administrative Law'
        else:
            return 'General'

    def retry_failed_years(self, failed_years):
        """Retry scraping for failed years with longer delays - KEEPING YOUR ORIGINAL METHOD"""
        print(f"\n🔄 Retrying {len(failed_years)} failed years with extended delays...")
        
        self.base_delay = 10  # Longer delays for retries
        recovered_cases = []
        
        for year in failed_years:
            print(f"🔄 Retry: {year}")
            
            # Extra long delay for problematic years
            time.sleep(random.uniform(10, 20))
            
            try:
                url = f"{self.base_url}/za/cases/ZACC/{year}/"
                response = self.session.get(url, timeout=30)
                
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    year_cases = self._extract_cases_from_page(soup, year, 'ZACC')
                    
                    if year_cases:
                        recovered_cases.extend(year_cases)
                        print(f"   ✅ Recovered {len(year_cases)} cases for {year}")
                    else:
                        print(f"   ⚠️ Still no cases found for {year}")
                else:
                    print(f"   ❌ Still failing: HTTP {response.status_code}")
                    
            except Exception as e:
                print(f"   ❌ Retry failed for {year}: {e}")
        
        return recovered_cases

    def show_available_courts(self):
        """NEW: Show all available courts"""
        print("\n🏛️ AVAILABLE SAFLII COURTS")
        print("="*60)
        
        by_priority = {}
        for code, info in self.courts.items():
            priority = info['priority']
            if priority not in by_priority:
                by_priority[priority] = []
            by_priority[priority].append((code, info))
        
        total_estimated = 0
        for priority in sorted(by_priority.keys()):
            print(f"\n🎯 Priority {priority}:")
            for code, info in by_priority[priority]:
                print(f"   {code:10} - {info['name']:35} ({info['estimated_cases']:,} cases)")
                total_estimated += info['estimated_cases']
        
        print(f"\n📊 Total Estimated Cases: {total_estimated:,}")
        print(f"📝 All new cases will have plain English summaries!")
        print("="*60)

# NEW: Convenience functions for easy usage
def load_constitutional_court_cases_robust():
    """Load Constitutional Court cases with robust error handling - KEEPING YOUR ORIGINAL FUNCTION"""
    scraper = SAFLIIScraper()
    
    print("🏛️ Starting Enhanced Constitutional Court Case Scraping")
    print("📝 All cases will have user-friendly summaries!")
    print("=" * 60)
    
    # Scrape with error handling
    cases, failed_years = scraper.scrape_constitutional_court_robust(1995, 2024)
    
    # Save initial results
    if cases:
        saved = scraper.save_cases_to_db(cases)
        print(f"💾 Saved {saved} cases from initial scraping")
    
    # Retry failed years
    if failed_years:
        print(f"\n🔄 Attempting to recover {len(failed_years)} failed years...")
        recovered_cases = scraper.retry_failed_years(failed_years)
        
        if recovered_cases:
            additional_saved = scraper.save_cases_to_db(recovered_cases)
            print(f"💾 Saved {additional_saved} additional cases from retry")
    
    # Final summary
    total_cases = len(cases) + len(recovered_cases) if 'recovered_cases' in locals() else len(cases)
    print(f"\n🎉 FINAL RESULTS:")
    print(f"   📚 Total cases collected: {total_cases}")
    print(f"   ✅ Successfully processed years: {30 - len(failed_years)}/30")
    print(f"   ❌ Remaining failures: {len(failed_years)}")
    
    return total_cases

def scrape_priority_courts(priority=3):
    """NEW: Scrape courts by priority level"""
    scraper = SAFLIIScraper()
    
    print(f"🎯 Starting Priority {priority} Court Scraping")
    print("📝 All cases will have user-friendly summaries!")
    print("=" * 60)
    
    cases, failed_attempts = scraper.scrape_multiple_courts(priority_limit=priority)
    
    if cases:
        saved = scraper.save_cases_to_db(cases)
        print(f"💾 Saved {saved} cases from priority {priority} scraping")
    
    return cases

def scrape_specific_courts(court_codes, start_year=2020, end_year=2024):
    """NEW: Scrape specific courts"""
    scraper = SAFLIIScraper()
    
    print(f"🎯 Starting Specific Court Scraping: {', '.join(court_codes)}")
    print("📝 All cases will have user-friendly summaries!")
    print("=" * 60)
    
    cases, failed_attempts = scraper.scrape_multiple_courts(
        court_codes=court_codes, 
        start_year=start_year, 
        end_year=end_year
    )
    
    if cases:
        saved = scraper.save_cases_to_db(cases)
        print(f"💾 Saved {saved} cases from specific court scraping")
    
    return cases

def quick_demo():
    """NEW: Quick demo with recent Constitutional Court cases"""
    print("🚀 Quick Demo: Recent Constitutional Court Cases")
    print("📝 All summaries will be in plain English!")
    print("=" * 50)
    
    scraper = SAFLIIScraper()
    cases, _ = scraper.scrape_multiple_courts(
        court_codes=['ZACC'], 
        start_year=2022, 
        end_year=2024
    )
    
    if cases:
        saved = scraper.save_cases_to_db(cases)
        print(f"✅ Demo complete: {saved} cases saved")
    
    return cases

def show_courts():
    """NEW: Show available courts"""
    scraper = SAFLIIScraper()
    scraper.show_available_courts()

if __name__ == '__main__':
    print("🏛️ Enhanced SAFLII Scraper")
    print("📝 Now with Plain English summaries for everyone!")
    print("="*50)
    print("Choose an option:")
    print("1. Quick Demo (Constitutional Court 2022-2024)")
    print("2. Original Constitutional Court scraping (1995-2024)")
    print("3. Priority 2 scraping (Constitutional + Appeal Courts)")
    print("4. Priority 3 scraping (+ Major High Courts)")
    print("5. All courts scraping (Priority 5)")
    print("6. Specific courts (choose your own)")
    print("7. Show available courts")
    
    choice = input("Enter choice (1-7): ").strip()
    
    if choice == '1':
        quick_demo()
    elif choice == '2':
        load_constitutional_court_cases_robust()
    elif choice == '3':
        scrape_priority_courts(priority=2)
    elif choice == '4':
        scrape_priority_courts(priority=3)
    elif choice == '5':
        scrape_priority_courts(priority=5)
    elif choice == '6':
        show_courts()
        courts = input("Enter court codes (e.g., ZACC,ZASCA,ZAGPJHB): ").strip().split(',')
        courts = [c.strip().upper() for c in courts]
        scrape_specific_courts(courts)
    elif choice == '7':
        show_courts()
    else:
        print("❌ Invalid choice")