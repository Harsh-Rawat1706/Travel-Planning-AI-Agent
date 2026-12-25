# Flight AI Agent

An AI-powered travel planning application that combines flight search, destination research, and itinerary generation in a Streamlit interface.

## Features

- Searches nearby origin and destination airports with AviationStack
- Finds hotels, attractions, activities, and sightseeing ideas with Tavily
- Generates day-by-day itineraries and polished travel reports with Groq
- Saves generated travel plans as Markdown files
- Persists LangGraph state in PostgreSQL
- Supports both Streamlit and command-line interfaces

## Requirements

- Windows with Python 3.10 or 3.11
- PostgreSQL database
- API keys for Groq, Tavily, and AviationStack

## Setup

Create and activate a virtual environment:

```powershell
py -3.11 -m venv project_env
.\project_env\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```dotenv
DATABASE_URL=postgresql://username:password@localhost:5432/database_name
GROQ_API_KEY=your_groq_api_key
LLM_MODEL=your_groq_model
TAVILY_API_KEY=your_tavily_api_key
AVIATIONSTACK_API_KEY=your_aviationstack_api_key
```

Ensure the PostgreSQL database from `DATABASE_URL` exists and is accessible.

## Run the Application

Start the Streamlit interface:

```powershell
streamlit run frontend.py --server.address=0.0.0.0 --server.port=$PORT --server.headless=true
```

Or run the command-line interface:

```powershell
python main.py
```

Generated reports are automatically saved in `travel_plans/`.

## Test

Run the unit tests:

```powershell
python -m unittest discover -s tests -p "test_*.py"
```

Test the database connection separately:

```powershell
python test.py
```
