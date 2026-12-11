# Purdue Gym Club

A class-management and reporting app for a Purdue student club. See [Stage-2.md](Stage-2.md) for the database design and [Stage-3.md](Stage-3.md) for the security, index, transaction, and test notes.

The app uses a React frontend, a Flask and SQLAlchemy backend, and SQLite by default. It supports creating, editing, and deleting classes and filtering the Active Sessions report by date, room, and category.

## Run locally

From the project directory, set up the backend and initialize the database:

```sh
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python init_db.py
python add_report_indexes.py
python app.py
```

In another terminal, start the frontend:

```sh
cd frontend
npm install
npm run dev
```

Open the address printed by Vite. The default database is SQLite at `backend/instance/gym.db`. To use PostgreSQL instead, set `DATABASE_URL` before initializing and starting the backend. Initialization creates missing tables and adds sample data only when the relevant tables are empty; it does not reset existing records.

The app tracks class capacities, not student bookings or attendance. The development server is intended for local use.

## Tests

From `backend`, run `.venv/bin/python -m unittest -v test_stage3`. From `frontend`, run `npm run build` to check the production build.

## AI Usage

The project owner designed and planned the project, set up the application, and directed implementation, debugging, and testing. OpenAI Codex assisted with writing and debugging code, developing tests, and preparing documentation. The class-management and report workflow was manually tested, and automated backend tests and a frontend build were run. Official documentation was consulted during the project. See [Stage-3.md](Stage-3.md) for details and references.
