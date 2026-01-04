# KitchenCoPilot

**A Web-Grounded, Consensus-Driven Kitchen Assistant**

KitchenCoPilot is a local-first AI system that suggests meal plans and answers cooking queries using only verifiable web data. Unlike generic recipe chatbots, KitchenCoPilot retrieves information from multiple real-world sources, validates it, and applies a **Consensus Protocol** before producing an answer.

The LLM (Qwen 2.5) is used strictly for reasoning and synthesis—not for inventing recipes or nutritional facts.

---

## Core Architecture
1. **Query Understanding:** Parses user intent and constraints (diet, time, cuisine).
2. **Web Retrieval:** Diversified search queries via a private **Whoogle** instance.
3. **Crawling:** Extraction of structured content from recipe sites using **Crawl4AI**.
4. **Consensus Engine:** Cross-references claims (ingredients/steps) across sources. Only claims meeting a threshold (e.g., 0.65) are retained.
5. **LLM Synthesis:** Generates the final recipe using *only* verified facts.

   <img width="1598" height="956" alt="image" src="https://github.com/user-attachments/assets/b11f06a1-d053-40cd-9957-bb264ce81999" />


---

## Technology Stack
- **LLM:** [Ollama](https://ollama.com/) (Model: `qwen2.5:7b-instruct`)
- **Search:** Whoogle (Privacy-friendly Google Search)
- **Crawler:** Crawl4AI (Clean HTML to Markdown conversion)
- **Backend:** FastAPI (Python)
- **Frontend:** Streamlit
- **Database:** PostgreSQL (Metadata) & FAISS (Vector Search)

---

## Setup Instructions

### 1. Prerequisites
- **Operating System:** Windows 10/11 (with Proactor Event Loop fix included), macOS, or Linux.
- **Python:** 3.10 or higher.
- **Docker:** Required for running Whoogle and PostgreSQL.
- **Ollama:** Installed and running.

### 2. Environment Setup
Clone the project and install the required Python libraries:
```bash
pip install fastapi uvicorn sqlalchemy psycopg2-binary faiss-cpu ollama crawl4ai beautifulsoup4 requests pydantic streamlit httpx
```

**Important: Install Playwright browsers for Crawl4AI:**
```bash
python -m playwright install chromium
```

### 3. Infrastructure (Docker)
Create a `docker-compose.yml` file in the root directory:
```yaml
version: '3.8'
services:
  whoogle-search:
    image: benbusby/whoogle-search
    ports:
      - "5000:5000"
    environment:
      - WHOOGLE_CONFIG_GET_ONLY=1
  
  postgres:
    image: postgres:15
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
      POSTGRES_DB: kitchencopilot
    ports:
      - "5432:5432"
```
Run the infrastructure:
```bash
docker-compose up -d
```

### 4. Local LLM Setup
Ensure Ollama is running and pull the Qwen 2.5 model:
```bash
ollama pull qwen2.5:7b-instruct
```

---

## Running the Project

You need to run the **Backend** and the **Frontend** in two separate terminal windows.

### Step 1: Start the FastAPI Backend
```bash
python -m app.main
```
*The backend will initialize the database on the first run and listen on `http://localhost:8000`.*

### Step 2: Start the Streamlit Frontend
```bash
streamlit run streamlit_app.py
```
*This will open the "Chef's Dashboard" in your browser at `http://localhost:8501`.*

---

## Project Structure
```text
kitchen_copilot/
├── app/
│   ├── api/            # API endpoints (query, recipes)
│   ├── consensus/      # Scoring logic & claim extraction
│   ├── db/             # Database models & connections
│   ├── llm/            # Ollama client wrapper
│   ├── retrieval/      # Whoogle & Crawl4AI logic
│   └── main.py         # Entry point (Windows fixes included)
├── streamlit_app.py    # Frontend UI
├── docker-compose.yml  # Database & Search services
└── requirements.txt    # Project dependencies
```

---

## Consensus Scoring Mechanism
The project implements a deterministic scoring formula for truth:
$$score = \frac{supporting\_sources}{total\_sources} \times average\_source\_credibility$$
- Only claims with a score above **0.55 - 0.65** are passed to the LLM.
- Low-agreement claims are discarded to prevent hallucinations.

---
