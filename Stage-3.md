# CS 348 Project: Stage 3

The app manages fitness classes for a Purdue student club. The local setup uses React, Flask, SQLAlchemy, and SQLite. See `README.md` for setup and `Stage-2.md` for the database design. The due date in the project instructions is December 11, 2026; check the submission folder for its exact deadline.

## SQL injection protection

The endpoints in `backend/app.py` use SQLAlchemy expressions, rather than inserting user text into SQL strings. For example, the report converts room and category IDs to integers, then builds a comparison against one of two fixed model fields. SQLAlchemy passes values as bound parameters. Class names are assigned as values to model fields rather than concatenated into an SQL command. The two SQL text statements (`SELECT 1` and SQLite `BEGIN`) are fixed strings and do not contain user input.

Input validation also rejects invalid dates, IDs, durations, and capacities. Validation and parameter binding have different purposes: validation checks whether a value makes sense; binding keeps values separate from SQL syntax. `backend/test_stage3.py` verifies that an injection-shaped class name is stored as text and that an injection-shaped numeric filter is rejected. This is a focused test, not proof that every possible attack is impossible.

## Indexes

Defined in `backend/models.py`:

| Index | Query it supports | Reason |
| --- | --- | --- |
| `ix_gym_class_starts_at` | Class list and date-filtered Active Sessions report | The list orders by start time; the report can filter a date range and orders results by start time. |
| `ix_gym_class_room_start` | Active Sessions filtered by room, optionally with a date range | Puts the equality filter on room first, then the time range/order. |
| `ix_gym_class_category_start` | Active Sessions filtered by category, optionally with a date range | Puts the equality filter on category first, then the time range/order. |

Room and category names also have unique constraints, which SQLite enforces using indexes; those constraints prevent duplicate names and can help queries by name. Each table's integer primary key is SQLite's row identifier. An optimizer chooses a plan based on the query and data; an index is not guaranteed to be used for every filter combination, and indexes add storage and write overhead. The seed database is too small for a meaningful performance benchmark. The tests use SQLite `EXPLAIN QUERY PLAN` to check representative room/date and category/date queries.

`backend/add_report_indexes.py` adds missing model indexes to an existing database with `checkfirst=True`; `create_all()` alone does not retrofit indexes to an existing table. Run it against the intended database after backing up important data:

```sh
cd backend
.venv/bin/python add_report_indexes.py
```

## Transactions and concurrency

The create/update and delete endpoints commit their database changes as transactions. If a commit raises, they roll back and re-raise; invalid class input also triggers a rollback. The report reads rows and aggregate statistics using two SELECTs. For SQLite it explicitly starts a read transaction so those SELECTs see the same database snapshot, then rolls back the read-only transaction after constructing the response. This avoids holding a read lock longer than the request.

For the local SQLite configuration, the app uses SQLite's normal serializable isolation and does not enable `read_uncommitted`. SQLite permits only one writer at a time; locks and busy errors are possible under concurrent use. The SQLite driver may otherwise use legacy transaction behavior in which SELECT alone does not begin a transaction, which is why the report starts one explicitly. A test uses two connections in WAL mode and commits a new class between the report's SELECTs: the first report remains consistent, and a later report sees the new class. The app does not itself enable WAL.

Limitations: there is no optimistic locking or version check. If two people edit the same class based on stale forms, a later save can overwrite an earlier save. The local app is intended for a small/single-user setting and is not ready for public deployment without authentication and additional protections. If `DATABASE_URL` points to PostgreSQL, the database's configured isolation applies; in typical READ COMMITTED mode the two report SELECTs are not guaranteed to share a snapshot. The SQLite-specific test and isolation claim should not be presented as proof for PostgreSQL.

## Verification

```sh
cd backend
.venv/bin/python -m unittest -v test_stage3
```

The isolated tests use temporary SQLite databases, not your existing project database. They cover CRUD/report behavior, injection-shaped values, validation rollback, representative index plans, uncommitted-write visibility and rollback, and a concurrent report snapshot. The frontend production build is checked with `npm run build` in `frontend`.

## AI Usage

I designed and planned the project, set up the application, and directed its implementation, debugging, and testing. I used OpenAI Codex as a coding assistant to help write and debug application code, develop tests, and prepare documentation. I manually tested the Stage 2 workflow for creating, editing, and deleting classes and generating a report. Automated backend tests and a frontend build were also run. Official SQLAlchemy and SQLite documentation was consulted during the project; links are below.

Before submission, add any other AI tools used and describe any additional code review, changes, or documentation checks you personally performed. Make sure you understand and can explain the code and design; the course requires meaningful student contribution and personal verification.

## Official references

- [SQLAlchemy: transactions and bound parameters](https://docs.sqlalchemy.org/en/20/tutorial/dbapi_transactions.html)
- [SQLAlchemy: SQLite transaction behavior](https://docs.sqlalchemy.org/en/20/dialects/sqlite.html#transactions-with-sqlite-and-the-sqlite3-driver)
- [SQLite: isolation](https://www.sqlite.org/isolation.html)
- [SQLite: query planner](https://www.sqlite.org/queryplanner.html)
- [SQLAlchemy: index creation](https://docs.sqlalchemy.org/en/20/core/constraints.html#sqlalchemy.schema.Index.create)

## Remaining for submission

- Review and understand the code, tests, and choices yourself; complete the AI Usage disclosure with your actual contribution and verification.
- Record the required 5-10 minute Stage 3 demo discussing injection protection, indexes and their supported queries, transactions/isolation and concurrency, and AI usage. Show the relevant code.
- Provide the application code as requested by the course; a live URL is optional unless seeking cloud-deployment extra credit. No cloud deployment has been made or verified.
