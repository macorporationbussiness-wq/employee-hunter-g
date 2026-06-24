# Employee Hunter AI

An intelligent CV matching system that uses AI to find the best candidates based on job descriptions.

## Features

- **CV Upload**: Upload candidate CVs in PDF or DOCX format
- **AI-Powered Search**: Search for matching candidates using natural language job descriptions
- **Intelligent Matching**: Uses TF-IDF and semantic similarity to match candidates
- **Comprehensive Analysis**: Extracts skills, experience, education, and contact information from CVs
- **Profile View**: View detailed candidate profiles with extracted information and match scores

## Setup

### Prerequisites

- Python 3.8+
- pip (Python package manager)

### Installation

1. Clone or extract the project
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Set up environment variables (create `.env` file if needed)

## Running the Application

Start the Flask server:

```bash
python app.py
```

The application will be available at:
- Local: `http://127.0.0.1:5000`
- Network: `http://192.168.1.4:5000` (or your machine IP)

## Usage

1. **Upload CVs**: Go to `/upload` page and upload candidate CVs
2. **Search**: Enter a job description on the home page to find matching candidates
3. **View Profiles**: Click "View Full Profile" to see detailed candidate information

## Database

- **Type**: ChromaDB (Vector Database)
- **Location**: `./cv_database/`
- **Storage**: Persistent local storage
- **Data**: CV text, metadata (name, email, skills, experience, education, etc.)

## Project Structure

```
employee_hunter_ai/
├── app.py                    # Main Flask application
├── config.py                 # Configuration settings
├── requirements.txt          # Python dependencies
├── cv_database/             # Vector database storage
├── src/
│   ├── core/               # Core AI matching logic
│   │   └── ai_matcher.py
│   ├── database/           # Database operations
│   │   └── chroma_db.py
│   ├── llm/               # LLM integration
│   │   ├── cv_analyzer.py
│   │   ├── gemini_client.py
│   │   └── skills_extractor.py
│   └── utils/             # Utility functions
│       ├── file_parser.py
│       └── text_cleaner.py
├── static/                # Static files (CSS, JS)
│   └── uploads/          # Uploaded CV files
└── templates/            # HTML templates
    ├── index.html
    ├── upload.html
    ├── results.html
    └── candidate_profile.html
```

## API Endpoints

- `GET /` - Home page
- `GET /upload` - CV upload page
- `POST /upload` - Upload a new CV
- `GET /search` - Search page
- `POST /search` - Search for matching candidates
- `GET /candidate_profile` - View candidate profile
- `POST /api/analyze_cv` - API endpoint for CV analysis
- `GET /debug/database` - View database contents
- `GET /debug/clear_database` - Clear database
- `GET /debug/cv_count` - Get CV count

## Troubleshooting

### Database Error
If you encounter database schema errors:
```bash
# Delete the database folder to start fresh
Remove-Item -Recurse -Force cv_database
```

### Gemini API Issues
If Gemini API is not configured, the app uses fallback methods to extract skills and analyze CVs.

## Technologies Used

- **Backend**: Flask (Python web framework)
- **Database**: ChromaDB (Vector database)
- **AI/ML**: TF-IDF, Cosine Similarity, Gemini API
- **File Processing**: pdfplumber, python-docx
- **Frontend**: HTML, CSS, JavaScript

## License

This project is provided as-is for candidate matching purposes.
