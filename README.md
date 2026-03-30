# Bank Branch REST & GraphQL API

A clean REST API and GraphQL API built with **FastAPI** and **SQLAlchemy** that exposes bank and branch data.

---

## Approach & Design Decisions

| Concern | Choice | Reason |
|---|---|---|
| Framework | FastAPI | Async-ready, auto-generates OpenAPI docs, built-in validation via Pydantic |
| ORM | SQLAlchemy 2.x | Decouples business logic from raw SQL; easy to swap databases |
| Database | SQLite (default) | Zero-config for local dev; change `DATABASE_URL` for Postgres in prod |
| Validation | Pydantic v2 schemas | Request/response contracts are explicit and self-documenting |
| GraphQL | Strawberry | Modern GraphQL library with excellent FastAPI integration |
| Testing | pytest + `TestClient` | In-memory SQLite per test run — no external dependencies |

### Project Structure

```
bank-api/
├── app/
│   ├── main.py        # App entry point, middleware, router registration
│   ├── database.py    # SQLAlchemy engine & session factory
│   ├── models.py      # ORM models  (Bank, Branch)
│   ├── schemas.py     # Pydantic schemas for request / response
│   ├── crud.py        # Reusable DB query helpers
│   ├── graphql.py     # GraphQL schema and resolvers
│   └── routers/
│       ├── banks.py   # GET /api/banks, GET /api/banks/{id}
│       └── branches.py# GET /api/branches, GET /api/branches/{ifsc}
├── tests/
│   └── test_api.py    # Full test suite (12 tests)
├── seed.py            # One-off script to load bank_branches.csv into the DB
├── requirements.txt
└── README.md
```

---

## Setup & Run

```bash
# 1. Clone & enter the repo
git clone <your-repo-url>
cd bank-api

# 2. Create a virtual environment
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Seed the database
python seed.py --csv bank_branches.csv

# 5. Run the server
uvicorn app.main:app --reload
```

The API will be available at:
- REST API: http://localhost:8000/api/
- GraphQL API: http://localhost:8000/gql
- API Docs: http://localhost:8000/docs

---

## API Endpoints

### REST API

#### Banks
- `GET /api/banks` - List all banks (paginated)
- `GET /api/banks/{id}` - Get bank details with all branches

#### Branches
- `GET /api/branches` - List branches (paginated, filterable by city/state)
- `GET /api/branches/{ifsc}` - Get specific branch details

### GraphQL API

Available at `/gql` with the following query:

```graphql
query {
  branches {
    edges {
      node {
        branch
        bank {
          name
        }
        ifsc
      }
    }
  }
}
```

---

## Testing

Run the test suite:
```bash
pytest tests/
```

---

## Time Taken

- Initial setup and REST API: ~2 hours
- GraphQL implementation: ~1 hour  
- Testing and fixes: ~1 hour
- Total: ~4 hours
pip install -r requirements.txt

# 4. Place the data file in the project root
#    Copy bank_branches.csv into bank-api/

# 5. Seed the database (takes ~1 min for 127k rows)
python seed.py --csv bank_branches.csv

# 6. Start the server
uvicorn app.main:app --reload
```

The API is now live at **http://127.0.0.1:8000**

Interactive docs (Swagger UI): **http://127.0.0.1:8000/docs**

---

## API Endpoints

### Banks

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/banks` | List all banks (`skip`, `limit` query params) |
| GET | `/api/banks/{bank_id}` | Get a bank and all its branches |

### Branches

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/branches` | Paginated branch list (filter by `city`, `state`) |
| GET | `/api/branches/{ifsc}` | Get a specific branch by IFSC code |

### Query Parameters — `/api/branches`

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `city` | string | — | Partial, case-insensitive city filter |
| `state` | string | — | Partial, case-insensitive state filter |
| `page` | int | 1 | Page number |
| `page_size` | int | 20 | Results per page (max 100) |

### Example Responses

**GET /api/banks/60**
```json
{
  "id": 60,
  "name": "ABHYUDAYA COOPERATIVE BANK LIMITED",
  "branches": [
    { "ifsc": "ABHY0065001", "branch": "ABHYUDAYA NAGAR", "city": "MUMBAI", ... }
  ]
}
```

**GET /api/branches/ABHY0065001**
```json
{
  "ifsc": "ABHY0065001",
  "branch": "ABHYUDAYA NAGAR",
  "address": "ABHYUDAYA NAGAR, NEHRU NAGAR, KURLA, MUMBAI - 400024",
  "city": "MUMBAI",
  "district": "GREATER MUMBAI",
  "state": "MAHARASHTRA",
  "bank": { "id": 60, "name": "ABHYUDAYA COOPERATIVE BANK LIMITED" }
}
```

---

## Running Tests

```bash
pytest tests/ -v
```

All 12 tests run against an **in-memory SQLite database** — no seeding required.

---

## Time Taken

~3 hours total:
- ~30 min — project scaffolding & DB models
- ~1 hr — API routes, schemas, CRUD layer
- ~45 min — seed script & CSV handling
- ~45 min — test suite

---

 env var pointing to a Postgres instance for production.

To use Postgres, update `app/database.py`:
```python
import os
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./bank_branches.db")
```
