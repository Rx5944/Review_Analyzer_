# Google Review Analyzer

A simple full-stack sentiment analysis dashboard using FastAPI, SQLite, Tailwind CSS, and Chart.js.

## Features

- Paste raw Google review text
- Analyze each review with OpenAI sentiment classification
- Store review text, sentiment, reason, and timestamp in SQLite
- Dashboard with total counts, sentiment distribution, review timeline, and recent reviews table
- AI-generated summary and loading spinner

## Project structure

- `backend/main.py` - FastAPI app and API endpoints
- `backend/analyzer.py` - OpenAI sentiment analysis logic
- `backend/database.py` - SQLite persistence functions
- `frontend/index.html` - UI layout and dashboard
- `frontend/script.js` - client-side behavior and Chart.js

## Setup

1. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

2. Set your OpenAI API key:

```bash
export OPENAI_API_KEY="your_api_key_here"
```

3. Start the app from the root folder:

```bash
uvicorn backend.main:app --reload
```

4. Open your browser at:

```text
http://127.0.0.1:8000
```

## Notes

- The app uses a local SQLite file at `backend/reviews.db`.
- If you want to reset stored reviews, delete `backend/reviews.db`.
