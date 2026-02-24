# Titanic-Dataset-Chat-Agent

An AI-powered chat agent for analyzing the Titanic dataset. Ask questions in natural language and get answers with visualizations.

## Features

- Natural language Q&A about Titanic dataset
- AI-powered analysis using GPT-4o-mini
- Interactive charts (bar, histogram, pie, line)
- Streamlit chat interface
- FastAPI backend with LangChain

## Project Structure

```
titanic-chat-agent/
├── backend/
│   ├── main.py          # FastAPI server
│   ├── agent.py         # LangChain agent setup
│   ├── tools.py         # query_tool + chart_tool
│   └── .env             # OPENAI_API_KEY
├── frontend/
│   └── app.py           # Streamlit chat UI
├── data/
│   └── titanic.csv      # Dataset
├── .gitignore
├── pyproject.toml       # UV package config
└── README.md
```

## Setup

### 1. Install UV

```bash
# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Create Virtual Environment and Install Dependencies

```bash
uv venv
uv pip install -e .
```

### 3. Activate Virtual Environment

```bash
# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

### 4. Set up Environment Variables

Create `.env` file in the `backend/` folder:
```
OPENAI_API_KEY=your-api-key-here
```

## Running the Application

### Start Backend (Terminal 1)

```bash
cd backend
uvicorn main:app --reload --port 8000
```

### Start Frontend (Terminal 2)

```bash
cd frontend
streamlit run app.py
```

### Access the Application

- Frontend: http://localhost:8501
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Example Questions

- "What percentage of passengers were male?"
- "Show me a histogram of passenger ages"
- "What was the average ticket fare?"
- "How many passengers embarked from each port?"
- "Show me survival rate by class as a bar chart"
- "What's the gender split? Show a pie chart"

## API Endpoints

### POST /chat

Request:
```json
{
  "question": "What percentage of passengers were male?"
}
```

Response:
```json
{
  "answer": "64.8% of passengers were male (577 out of 891 passengers).",
  "chart": null
}
```

## Tech Stack

- **Backend**: FastAPI, LangChain, OpenAI GPT-4o-mini
- **Frontend**: Streamlit, Plotly
- **Data**: Pandas
- **Package Manager**: UV
