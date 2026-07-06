# Ads Finance

This is the internal finance and workflow management system for our agency. It handles the entire lifecycle of campaign finances—from creating initial estimates and processing purchase orders, all the way to generating Insertion Orders (IOs) and Release Orders (ROs). It also includes a multi-level approval process involving team leads and the finance department.

## Tech Stack

- **Backend:** FastAPI, SQLAlchemy (ORM), Alembic (Migrations)
- **Database:** PostgreSQL (with `psycopg2` & `asyncpg`)
- **Frontend:** HTML templates (Jinja2) styled with Tailwind CSS
- **PDF Generation:** ReportLab (for generating IOs, ROs, and Estimates)
- **Task Queue:** Celery & Redis
- **Data Processing:** Pandas & Openpyxl

## Core Workflows

The app is built around a few key user journeys based on roles (Team Lead, Finance, Admin, etc.):

1. **Estimates:** Create an estimate for a campaign.
2. **Purchase Orders:** Once approved by the client, attach the PO to the estimate.
3. **Insertion Orders (IO):** Generate an IO and select the vendor/team lead.
4. **IO Approval:** Team Leads review the IO against the PO and approve/reject.
5. **Release Orders (RO):** After IO approval, ROs are generated for the vendors.
6. **RO Approval:** Finance gives the final sign-off on the ROs.

## Local Development Setup

Follow these steps to get the project running on your local machine.

### 1. Python Environment

Create a virtual environment and install the dependencies:

```bash
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Frontend Assets (Tailwind)

We use Tailwind for styling. Make sure you have Node.js installed, then install the packages and start the CSS watcher:

```bash
npm install
npm run dev:css
```

*Note: Keep this running in a separate terminal tab so your CSS updates automatically when you change templates.*

### 3. Database Setup & Initialization

Make sure your local PostgreSQL and Redis servers are running. (Check `server/settings.py` or your environment variables for the exact connection strings).

Run the database migrations:

```bash
alembic upgrade head
```

Next, seed the database. This script will set up the necessary roles, permissions, departments, dummy users, and import the initial client list (`files/client_list_1_cleaned.xlsx`):

```bash
python initialize_db.py
```

### 4. Running the Server

Start the FastAPI development server:

```bash
uvicorn main:app --reload
```
or 
```bash
fastapi dev main.py
```

The app will be available at `http://localhost:8000/ads-finance`.

## Documentation

For more detailed flowcharts of the exact user journeys and approvals, check out the `documentation/user_journey.md` file.
