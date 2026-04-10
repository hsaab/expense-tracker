# Chase Expense Analysis Tracker

A personal finance app that connects to your Chase credit cards, pulls in all your transactions, and automatically finds subscriptions you might be wasting money on.

## What does this app do?

**The problem:** Most people have recurring charges on their credit cards that they've forgotten about -- old free trials that started billing, duplicate streaming services, small $2-5 charges that are easy to miss, or subscriptions that quietly raised their prices.

**The solution:** This app connects to your Chase credit cards (via Plaid, the same secure service used by Venmo and Mint), downloads your transaction history, and runs an analysis that:

- **Detects all your subscriptions** -- Netflix, Spotify, gym memberships, SaaS tools, etc.
- **Scores each one for "rogue" risk** (0-100) -- higher means more likely to be something you should cancel
- **Flags specific problems** like:
  - Subscriptions you haven't used in months (forgot about them?)
  - Price increases vs what you used to pay
  - Duplicate services in the same category (e.g. Netflix AND Hulu AND Disney+)
  - Tiny charges under $10/mo that fly under the radar
- **Shows your spending dashboard** -- category breakdown, monthly trends, per-card comparison
- **Estimates how much you'd save** if you cancelled the flagged items

## Quick look at the pages

| Page | What it shows |
|------|--------------|
| **Dashboard** | Total spend, category pie chart, monthly trend line, quick stats |
| **Connect cards** | Link your Chase cards via Plaid, or load demo data to explore |
| **Subscriptions** | Every detected recurring charge with rogue score and keep/cancel/review buttons |
| **Rogue expenses** | Alert cards for the worst offenders -- stale subs, price hikes, duplicates, micro-charges |
| **Transactions** | Searchable table of every transaction across both cards |

## How to run it

You need two things installed on your computer: **Python 3.11+** and **Node.js 18+**. If you're not sure, open a terminal and type `python3 --version` and `node --version`.

### Step 1: Download the code

```bash
git clone https://github.com/hsaab/expense-tracker.git
cd expense-tracker
```

### Step 2: Start the backend (the server)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate      # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

Leave this terminal running and open a **new** terminal for the next step.

### Step 3: Start the frontend (the website)

```bash
cd frontend
npm install
npm run dev
```

### Step 4: Open the app

Go to **http://localhost:5173** in your browser (the terminal will show the exact port).

Click **"Load demo data"** on the Connect page to populate the app with realistic sample data -- two Chase cards, ~200 transactions, and 15 subscriptions. No Plaid account needed for this.

## Want to use real Chase data?

If you want to connect your actual Chase cards instead of demo data:

1. Create a free account at [dashboard.plaid.com](https://dashboard.plaid.com/signup)
2. Go to **Keys** in the Plaid dashboard sidebar
3. Copy your **client_id** and **Sandbox secret**
4. Edit `backend/.env` and paste them in:
   ```
   PLAID_CLIENT_ID=your_client_id_here
   PLAID_SECRET=your_sandbox_secret_here
   PLAID_ENV=sandbox
   ```
5. Restart the backend
6. On the Connect page, click **"Connect a Chase card"** and use Plaid's sandbox test credentials

To connect real (non-sandbox) Chase cards, you'll need Plaid Development or Production access, which requires approval from Plaid.

## How the rogue scoring works

Each subscription gets a score from 0 to 100. The higher the score, the more likely it's something worth cancelling.

| Factor | Points (0-25) | What it checks |
|--------|--------------|----------------|
| **Recency** | 0-25 | When was it last charged? If 60+ days ago, it might be forgotten |
| **Price change** | 0-25 | Did the last charge go up compared to your average? |
| **Overlap** | 0-25 | Do you have multiple subscriptions in the same category? |
| **Micro-charge** | 0-25 | Is it a small $1-10 charge that's easy to overlook? |

Anything scoring **60 or above** gets flagged as "rogue" with a recommendation to review or cancel.

## Tech stack (for developers)

- **Backend:** Python, FastAPI, SQLAlchemy, SQLite, Plaid Python SDK
- **Frontend:** TypeScript, React, Vite, TailwindCSS, Recharts, react-plaid-link
- **Data:** Plaid API for bank connectivity, or built-in demo data seeder

## Project structure

```
expense-tracker/
  backend/
    app/
      main.py               # API server
      models.py              # Database tables
      routers/               # API endpoints (plaid, accounts, transactions, etc.)
      services/              # Business logic (Plaid sync, rogue scoring, demo seeder)
    requirements.txt
    .env.example
  frontend/
    src/
      components/            # Reusable UI pieces (charts, tables, cards)
      pages/                 # Full pages (Dashboard, Subscriptions, etc.)
      services/api.ts        # Talks to the backend
    package.json
```

## Running tests

```bash
cd backend
source .venv/bin/activate
pytest -q
```
