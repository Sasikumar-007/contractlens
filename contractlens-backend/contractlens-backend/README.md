# ContractLens — Full Stack Setup Guide

## Architecture

```
contractlens/          ← Frontend (HTML/CSS/JS)
contractlens-backend/  ← Backend (FastAPI + Python)
  ├── main.py               ← FastAPI app entry point
  ├── app/
  │   ├── config.py          ← All env vars in one place
  │   ├── db/database.py     ← SQLAlchemy models + pgvector
  │   ├── services/
  │   │   ├── pdf_parser.py  ← PDF extraction + clause segmentation
  │   │   ├── embedder.py    ← OpenAI embeddings (batched)
  │   │   ├── classifier.py  ← AI risk scoring (15 categories)
  │   │   ├── retriever.py   ← Hybrid search (semantic + BM25)
  │   │   └── analyser.py    ← Pipeline orchestrator
  │   ├── routers/analysis.py← All API endpoints
  │   └── models/schemas.py  ← Pydantic request/response models
  ├── docker-compose.yml     ← PostgreSQL + pgvector
  ├── requirements.txt
  └── .env.example
```

---

## Step 1 — Prerequisites

Install these if you haven't already:
- Python 3.11+ → https://python.org
- Docker Desktop → https://docker.com/products/docker-desktop
- Git (optional)

---

## Step 2 — Get an OpenAI API Key

1. Go to https://platform.openai.com
2. Sign up / log in
3. Go to API Keys → Create new secret key
4. Copy it — you'll need it in Step 4

Cost estimate for testing: ~$0.05–0.20 per contract analysed

---

## Step 3 — Install backend dependencies

```bash
cd contractlens-backend
pip install -r requirements.txt
```

---

## Step 4 — Configure environment variables

```bash
# Copy the example env file
copy .env.example .env          # Windows
cp .env.example .env            # Mac/Linux

# Edit .env and set your OpenAI key:
OPENAI_API_KEY=sk-your-actual-key-here
```

---

## Step 5 — Start the database (PostgreSQL + pgvector)

```bash
# In contractlens-backend/
docker-compose up -d

# Verify it's running:
docker-compose ps
# Should show: contractlens_db   Up
```

---

## Step 6 — Start the backend API

```bash
# In contractlens-backend/
uvicorn main:app --reload --port 8000
```

You should see:
```
INFO: ContractLens API starting...
✅ Database tables ready
INFO: Uvicorn running on http://127.0.0.1:8000
```

Test it: open http://localhost:8000/docs — you'll see the interactive API documentation.

---

## Step 7 — Start the frontend

Open a new terminal:

```bash
# In contractlens/ (the frontend folder)
cd contractlens
python3 -m http.server 3000     # Mac/Linux
python -m http.server 3000      # Windows
```

Open http://localhost:3000

---

## You should now have:

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |
| Database | localhost:5432 |

---

## Testing the full flow

1. Go to http://localhost:3000
2. Click "Analyse my contract"
3. Upload any PDF contract (use a sample from the internet)
4. Watch the progress bar — analysis takes 30–60 seconds
5. Get redirected to the results page with real AI analysis

---

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/upload | Upload a PDF |
| GET | /api/status/{id} | Poll analysis status |
| GET | /api/results/{id} | Get full results |
| POST | /api/ask/{id} | Ask a question about the contract |
| DELETE | /api/document/{id} | Delete a document |
| GET | /api/health | Health check |

---

## Deployment to production

### Frontend → Netlify (free)
1. Drag the `contractlens/` folder to netlify.com/drop
2. Done. You get a live URL instantly.

### Backend → Railway (free tier)
1. Push `contractlens-backend/` to a GitHub repo
2. Go to railway.app → New Project → Deploy from GitHub
3. Add environment variables (OPENAI_API_KEY, DATABASE_URL)
4. Railway auto-detects FastAPI and deploys

### Database → Supabase (free tier)
1. Create a project at supabase.com
2. Enable pgvector extension in SQL editor: `CREATE EXTENSION vector;`
3. Copy the connection string into DATABASE_URL

### Update frontend API_BASE
In `upload.html` and `results.html`, change:
```js
const API_BASE = 'http://localhost:8000';
// to:
const API_BASE = 'https://your-railway-app.railway.app';
```

---

## Troubleshooting

**"Cannot connect to API server"**
→ Make sure uvicorn is running on port 8000

**"Database not available"**
→ Run `docker-compose up -d` and wait 10 seconds

**"No clauses extracted"**
→ The PDF is likely a scanned image. Try a text-based PDF.

**OpenAI errors**
→ Check your API key in .env and ensure you have credits

---

## Cost breakdown (per contract analysed)

| Service | Cost |
|---|---|
| Embedding (clauses) | ~$0.001 |
| GPT-4o-mini (classification) | ~$0.02–0.10 |
| Total per contract | ~$0.02–0.10 |
