# LawBot SA

A legal research platform for South African case law. Provides plain English summaries of legal cases for non-lawyers.

## Features

- Search South African legal cases from SAFLII
- Plain English summaries of legal jargon
- Practice area categorization (Constitutional, Labour, Commercial, Criminal Law)
- Related case suggestions
- SQLite database of landmark cases

## Project Structure

```
lawbot-sa/
├── app.py                 # Main Flask application
├── case_scraper.py        # SAFLII web scraper
├── smart_legal_search.py  # Enhanced search functionality
├── practice_areas.py      # Practice area definitions
├── lawbot.db              # SQLite database
├── templates/
│   └── index.html         # Web interface
└── requirements.txt       # Python dependencies
```

## Prerequisites

- Python 3.8 or higher

## Installation

1. **Clone or download the project**

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**

   On Windows:
   ```bash
   venv\Scripts\activate
   ```

   On macOS/Linux:
   ```bash
   source venv/bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install flask python-dateutil requests beautifulsoup4
   ```

## Running the Application

1. **Activate virtual environment** (if not already active)
   ```bash
   # Windows
   venv\Scripts\activate

   # macOS/Linux
   source venv/bin/activate
   ```

2. **Start the Flask server**
   ```bash
   python app.py
   ```

3. **Access the application**

   Open your browser and go to: http://localhost:5000

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Web interface |
| `/api/search` | POST | Search cases (JSON body: `{"query": "search term"}`) |
| `/api/related/<citation>` | GET | Get related cases |
| `/api/suggestions` | GET | Get search suggestions |

## Populating the Database

The database is automatically initialized with landmark cases on first run. To scrape additional cases from SAFLII:

```bash
python case_scraper.py
```

## Security Notes

This application currently has no authentication. The secret key in `app.py` should be changed before any production use:

```python
app.secret_key = 'your-secret-key-here'  # Change this!
```

## License

This project is for educational purposes.
