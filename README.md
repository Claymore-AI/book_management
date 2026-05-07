# Book Management System

A feature-rich REST API built with **FastAPI**, **SQLAlchemy ORM**, **Alembic** migrations and **PostgreSQL**, following a clean layered architecture with Repository, Query Object, Interface, Domain Service and Orchestration patterns.

---

## Architecture

```
app/
├── models/                         ← SQLAlchemy ORM models (Alembic source of truth)
│   ├── author.py
│   ├── book.py
│   └── user.py
│
├── schemas/                        ← Pydantic v2 request / response schemas
│   ├── author.py
│   ├── book.py
│   └── user.py
│
├── db/
│   └── session.py                  ← AsyncSession factory + get_session()
│
├── services/                       ← One sub-package per domain
│   ├── books/
│   │   ├── interfaces/             ← IBookRepository, IBookService  (ABCs)
│   │   ├── queries/                ← ORM query builders  (book_query.py)
│   │   ├── repositories/           ← BookRepository  implements IBookRepository
│   │   └── book_service.py         ← pure domain logic
│   ├── authors/
│   │   ├── interfaces/             ← IAuthorRepository
│   │   ├── queries/                ← author_query.py
│   │   ├── repositories/           ← AuthorRepository
│   └── users/
│       ├── interfaces/             ← IUserRepository
│       ├── queries/                ← user_query.py
│       ├── repositories/           ← UserRepository
│       └── user_service.py
│
├── orchestration/
│   └── book_orchestration_service.py  ← opens session → wires repos → delegates
│
├── api/v1/
│   ├── endpoints/                  ← thin HTTP handlers, no business logic
│   │   ├── books.py
│   │   └── auth.py
│   ├── dependencies.py             ← JWT auth guard, DI helpers
│   └── router.py
│
└── main.py                         ← FastAPI factory, lifespan, middleware

alembic/
├── env.py                          ← async-aware Alembic environment
├── script.py.mako
└── versions/
    └── 0001_initial_schema.py      ← first migration (auto-generated from models)
```

### Layer responsibilities

| Layer | Pattern | Rule |
|---|---|---|
| `models/` | ORM Model | Single source of truth for DB schema |
| `schemas/` | DTO | HTTP in/out; no ORM imports |
| `services/*/interfaces/` | Interface (ABC) | Contract only; no logic |
| `services/*/queries/` | Query Object | Build SQLAlchemy `Select` stmts; no execution |
| `services/*/repositories/` | Repository | Execute queries; map ORM → domain |
| `services/*/[domain]_service.py` | Domain Service | Business rules; no session, no HTTP |
| `orchestration/` | Orchestration | Open session, wire repos, call services |
| `api/` | Controller | HTTP only; calls orchestration service |

---

## Quick Start

### Option A — Docker Compose (recommended)

```bash
git clone <repo-url> && cd book_management
cp .env.example .env
docker-compose up --build
```

API: http://localhost:8000 · Swagger: http://localhost:8000/docs

### Option B — Local

```bash
# 1. Virtual env + dependencies
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 2. Configure
cp .env.example .env          # edit DATABASE_URL and JWT_SECRET_KEY

# 3. Create DB and run migrations
createdb book_management
alembic upgrade head

# 4. Start
uvicorn app.main:app --reload
```

---

## 🗄️ Alembic Migrations

```bash
# Apply all pending migrations
alembic upgrade head

# Create a new migration after changing a model
alembic revision --autogenerate -m "add isbn index"

# Roll back one migration
alembic downgrade -1

# Show current revision
alembic current

# Show full history
alembic history
```

---

## 📡 API Reference

### Auth

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/api/v1/auth/register` | — | Register |
| POST | `/api/v1/auth/login` | — | Login → JWT |
| GET | `/api/v1/auth/me` | ✅ | Current user |

### Books

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/api/v1/books` | — | List + filter + paginate |
| GET | `/api/v1/books/{id}` | — | Get by ID |
| POST | `/api/v1/books` | ✅ | Create |
| PATCH | `/api/v1/books/{id}` | ✅ | Partial update |
| DELETE | `/api/v1/books/{id}` | ✅ | Delete |
| POST | `/api/v1/books/bulk-import` | ✅ | Bulk import JSON / CSV |
| GET | `/api/v1/books/export` | — | Export JSON / CSV |
| GET | `/api/v1/books/{id}/recommendations` | — | Recommendations |

### Query params for `GET /api/v1/books`

| Param | Type | Example |
|---|---|---|
| `title` | string | `?title=1984` |
| `author` | string | `?author=Orwell` |
| `genre` | string | `?genre=Fiction` |
| `year_from` | int | `?year_from=1940` |
| `year_to` | int | `?year_to=1960` |
| `page` | int | `?page=2` |
| `page_size` | int | `?page_size=20` |
| `sort_by` | string | `?sort_by=published_year` |
| `sort_order` | string | `?sort_order=desc` |

Valid `sort_by` values: `title`, `published_year`, `genre`, `created_at`

---

## 🔐 Authentication

```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","email":"alice@example.com","password":"password123"}'

# Login
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"password123"}' | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# Create book
curl -X POST http://localhost:8000/api/v1/books \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"1984","author_name":"George Orwell","genre":"Fiction","published_year":1949}'
```

---

## 📥 Bulk Import

```bash
# JSON
curl -X POST http://localhost:8000/api/v1/books/bulk-import \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@scripts/sample_books.json"

# CSV
curl -X POST http://localhost:8000/api/v1/books/bulk-import \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@scripts/sample_books.csv"
```

---

## 📤 Export

```bash
curl "http://localhost:8000/api/v1/books/export?fmt=json" -o books.json
curl "http://localhost:8000/api/v1/books/export?fmt=csv&genre=Fiction" -o fiction.csv
```

---

## 🧪 Tests

```bash
pytest                              # all tests
pytest tests/unit/                  # unit only
pytest tests/integration/           # integration only
pytest --cov=app --cov-report=term-missing
```

---

## 🏷️ Valid Genres

`Fiction` `Non-Fiction` `Science` `History` `Biography` `Fantasy` `Mystery` `Thriller` `Romance` `Horror` `Self-Help` `Technology` `Philosophy` `Poetry` `Children`

---

## 🛡️ Rate Limiting

Default **60 req/min** per IP. Override with `RATE_LIMIT_PER_MINUTE` in `.env`.

---

## 📖 Docs

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
