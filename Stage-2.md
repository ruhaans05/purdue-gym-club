# CS 348 Project: Stage 2

## Purdue Gym Club

This project manages fitness classes for a Purdue student club. The class page lets an organizer add, edit, and delete classes. The report filters classes by date, room, and category and shows the number of classes, average duration, and total capacity.

## Database design

- `room`: `id` (primary key), `name` (unique).
- `category`: `id` (primary key), `name` (unique).
- `gym_class`: `id` (primary key), `name`, `starts_at`, `duration`, `capacity`, `room_id` (foreign key to `room.id`), and `category_id` (foreign key to `category.id`).

Each class belongs to one room and one category; a room or category can have many classes. Duration is in minutes. Capacity is the maximum number of places, not a count of actual bookings. The application does not currently implement student registrations.

```mermaid
erDiagram
    ROOM ||--o{ GYM_CLASS : hosts
    CATEGORY ||--o{ GYM_CLASS : groups
    ROOM {
        integer id PK
        string name UK
    }
    CATEGORY {
        integer id PK
        string name UK
    }
    GYM_CLASS {
        integer id PK
        string name
        datetime starts_at
        integer duration
        integer capacity
        integer room_id FK
        integer category_id FK
    }
```

## Implementation

The React interface calls the Flask API. The class endpoints in `backend/app.py` validate and save changes using SQLAlchemy. `/api/options` reads rooms and categories from the database for the dropdowns. `/api/report` applies the selected filters and uses SQL aggregate functions for the totals. `backend/models.py` defines the tables and relationships.

For local development the app defaults to SQLite. A PostgreSQL database can be used by setting `DATABASE_URL`. Initialize a new database with `backend/.venv/bin/python backend/init_db.py`, then start the backend with `backend/.venv/bin/python backend/app.py`. In another terminal, run `npm run dev` from `frontend` and open the displayed address. The initialization script adds example rooms, categories, and a class when those tables are empty; it does not reset existing data.

## AI Usage

OpenAI Codex assisted with project planning, implementation, debugging, testing, and interface design. Automated checks performed so far include the frontend production build, API create/update/delete and report checks, and a browser check of creating and editing a class and filtering the report. The browser automation did not complete the deletion confirmation; deletion was also checked through the API.

Before submission, add an accurate account of your own review, tests, and modifications. Do not claim work you have not done. Be prepared to explain the database design, queries, and code in your own words. The course policy requires meaningful student contribution and verification against official documentation.

## Documentation consulted

- SQLAlchemy's [select tutorial](https://docs.sqlalchemy.org/en/20/tutorial/data_select.html) and [parameter guidance](https://docs.sqlalchemy.org/en/20/tutorial/dbapi_transactions.html) describe query construction and bound parameters.
- Flask-SQLAlchemy's [configuration guide](https://flask-sqlalchemy.palletsprojects.com/en/stable/config/) explains SQLite paths relative to the Flask instance folder.
- React's [select documentation](https://react.dev/reference/react-dom/components/select) describes controlled dropdowns and their change handlers.

## Still to do

- Review and test the app and code yourself; verify framework and database details using official documentation.
- Record the required 5–15 minute demo, including the database design, add/edit/delete operations, code, dynamic dropdown query, and the report before and after a data change.
- Check the current Brightspace submission instructions and deadline before submitting.
