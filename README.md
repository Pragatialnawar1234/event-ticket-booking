# Ticketly — Event Ticket Booking System

A full-stack event ticket booking MVP built with FastAPI, SQLAlchemy, SQLite and React. Includes JWT authentication, event search and administration, seat-aware bookings, cancellation, and backend tests.

## Stack
- Backend: Python 3.10+, FastAPI, SQLAlchemy, SQLite, JWT
- Frontend: React, Vite, HTML5, CSS3
- Tests: pytest + FastAPI TestClient

## Run locally

### Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
API docs: http://localhost:8000/docs

### Frontend (new terminal)
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173.

The SQLite database `events.db` is created automatically in the backend working directory. The first registered account has the `user` role. For local admin testing, register an account and update its `role` to `admin` in the `users` table using SQLite; then log in again. This is a local assessment shortcut, not a production admin provisioning flow.

## API overview
- `POST /api/auth/register`, `POST /api/auth/login`
- `GET /api/events`, `GET /api/events/search`
- `POST /api/events`, `PUT /api/events/{id}`, `DELETE /api/events/{id}` (admin)
- `POST /api/events/{id}/book`, `POST /api/events/{id}/add-seats` (admin)
- `GET /api/bookings/me`, `POST /api/bookings/{id}/cancel`

Send protected requests with `Authorization: Bearer <access_token>`.

## Tests
```bash
cd backend
pytest -q
```
The test suite covers registration/login, duplicate email rejection, authentication requirements and ticket-count validation. Run the command and record the actual result before submission; do not claim tests passed without running them.

## My AI Usage
I used ChatGPT as an AI development assistant during this assessment to help break down the requirements, propose a project structure, draft initial API and UI code, and identify business rules and test cases. I reviewed and adapted the generated code, ran the application and tests locally, and remain responsible for understanding and verifying the implementation. AI accelerated scaffolding, but generated code still requires human review, especially around security, database concurrency, and edge cases.

## Current limitations / next steps
This is a time-boxed kata MVP. Before production use, configure a strong environment-based JWT secret, add database migrations, implement atomic/transaction-safe seat updates for the chosen database, add comprehensive authorization and edge-case tests, validate date/time zones, add pagination, and build full admin screens. The current frontend provides registration/login, event search/listing, booking and a booking summary; admin operations are available through the API docs.

## Screenshots
Add genuine screenshots of the running application here before final submission.
