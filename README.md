# AI Sales & Inventory Copilot

An AI-powered conversational analytics assistant designed for FMCG beverage companies. It allows business users to query product catalogs, weekly transactions, campaign ROIs, and stock alerts in natural language—bypassing traditional business analyst queues.

---

## 🚀 Key Features

1. **Natural Language to SQL**: Translates business questions (e.g., *"Show top category by revenue"*) into executable SQL.
2. **AI Insight Generator**: Automatically extracts trends, business implications, and actionable recommendations.
3. **Visualization Engine**: Dynamic column-mapping translates query results into responsive Plotly charts.
4. **Executive Summary Mode**: Translates technical statements (e.g., *"Sales up 18%"*) into corporate statements (*"Promotions are driving customer interest in the South"*).
5. **Inventory Risk Alerts**: Detects stockouts and critical depletion logs with logistics replenishment recommendations.
6. **Promotion Effectiveness & Campaign ROI**: Computes CPC, CTR, CVR, and ROI leaderboard metrics for marketing investments.
7. **Conversational Memory**: Resolves pronouns (e.g., *"them"*, *"those regions"*) across message turns.

---

## 🛠️ Tech Stack

* **Frontend**: React, Tailwind CSS, Plotly.js, Lucide Icons, Vite
* **Backend**: FastAPI, SQLAlchemy, Uvicorn, Python
* **Database**: PostgreSQL (with automatic SQLite fallback for local running)
* **LLM Integration**: Google Gemini API (`gemini-1.5-flash` model)

---

## 🗺️ Project Architecture

```mermaid
graph TD
    User([Business Executive]) <-->|Natural Language Queries| FE[React / Tailwind Frontend]
    FE <-->|REST API JSON| BE[FastAPI Backend]
    BE <-->|API Prompt & History| LLM[Gemini API]
    BE <-->|Read-Only SQL Queries| DB[(PostgreSQL / SQLite Database)]
```

For a detailed schema layout, check the [Design Brief](file:///c:/Users/MEDHA%20TRUST/Downloads/AI%20Sales%20&%20Inventory%20Copilot/docs/design_brief.md).

---

## 📦 Quick Start: Run Locally

### 1. Prerequisite: Generate and Seed Data
Before starting the servers, generate the synthetic dataset and seed the SQLite database:
```bash
# 1. Generate CSV files
python data_generation/generate_data.py

# 2. Install database dependencies
pip install sqlalchemy python-dotenv psycopg2-binary

# 3. Create tables and seed data
python database/seed_data.py
```

### 2. Run the Backend (FastAPI)
```bash
cd backend
# 1. Install dependencies
pip install -r requirements.txt

# 2. Add your Gemini Key in a .env file (Optional: fallbacks to heuristics if empty)
# GEMINI_API_KEY=AIzaSy...

# 3. Start the server
uvicorn app.main:app --reload --port 8000
```
API endpoints will be live at `http://localhost:8000`.

### 3. Run the Frontend (React + Vite)
```bash
cd frontend
# 1. Install dependencies
npm install

# 2. Start Vite server
npm run dev
```
Open `http://localhost:5173` to interact with the dashboard.

---

## 🐳 Docker Deployment

To spin up the entire multi-container stack (PostgreSQL, FastAPI Backend, React Frontend) via Docker Compose:

1. Open `deployment/docker-compose.yml`.
2. Run from the project root:
```bash
docker-compose -f deployment/docker-compose.yml up --build
```
* The frontend will be hosted at `http://localhost:3000`.
* The backend will be hosted at `http://localhost:8000`.

---

## 📂 Repository Structure

* [backend/](file:///c:/Users/MEDHA%20TRUST/Downloads/AI%20Sales%20&%20Inventory%20Copilot/backend): FastAPI web server and Gemini LLM interface.
* [frontend/](file:///c:/Users/MEDHA%20TRUST/Downloads/AI%20Sales%20&%20Inventory%20Copilot/frontend): React frontend user interface and Plotly component.
* [database/](file:///c:/Users/MEDHA%20TRUST/Downloads/AI%20Sales%20&%20Inventory%20Copilot/database): Schema files and database seeding scripts.
* [data_generation/](file:///c:/Users/MEDHA%20TRUST/Downloads/AI%20Sales%20&%20Inventory%20Copilot/data_generation): Python script creating synthetic FMCG datasets.
* [docs/](file:///c:/Users/MEDHA%20TRUST/Downloads/AI%20Sales%20&%20Inventory%20Copilot/docs): Design decisions brief and engineering reflections.
* [deployment/](file:///c:/Users/MEDHA%20TRUST/Downloads/AI%20Sales%20&%20Inventory%20Copilot/deployment): Dockerfiles and cloud hosting configurations.
