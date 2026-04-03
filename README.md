# Finance Data Processing and Access Control Backend

A Django REST Framework backend for a **Finance Dashboard System** with role-based access control, financial record management, and dashboard summary APIs.

---

## Tech Stack

| Layer        | Technology                          |
|--------------|-------------------------------------|
| Language     | Python 3.10+                        |
| Framework    | Django 4.2 + Django REST Framework  |
| Auth         | JWT (via `djangorestframework-simplejwt`) |
| Database     | SQLite (file-based, zero config)    |
| Filtering    | `django-filter`                     |

---

## Project Structure

```
finance_backend/
├── finance_backend/        # Project config (settings, urls, wsgi)
├── users/                  # User model, auth, role management
│   ├── models.py           # Custom User with roles
│   ├── serializers.py      # Login, create, update serializers
│   ├── permissions.py      # IsAdmin, IsAnalystOrAdmin, CanManageRecords
│   ├── views.py            # Login, Me, User CRUD
│   └── management/
│       └── commands/
│           └── seed_data.py  # Sample data seeder
├── finance/                # Financial records (transactions)
│   ├── models.py           # Transaction model with soft delete
│   ├── serializers.py      # Validation serializers
│   ├── filters.py          # Date, type, category, amount filters
│   └── views.py            # CRUD with role-based enforcement
├── dashboard/              # Summary and analytics APIs
│   └── views.py            # Summary, monthly/weekly trends, category breakdown
├── manage.py
└── requirements.txt
```

---

## Setup Instructions

### 1. Clone / Extract the project

```bash
cd finance_backend
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run database migrations

```bash
python manage.py makemigrations users
python manage.py makemigrations finance
python manage.py migrate
```

### 5. Seed sample data

```bash
python manage.py seed_data
```

This creates three test users:

| Role     | Email                    | Password    |
|----------|--------------------------|-------------|
| Admin    | admin@finance.com        | admin123    |
| Analyst  | analyst@finance.com      | analyst123  |
| Viewer   | viewer@finance.com       | viewer123   |

### 6. Start the development server

```bash
python manage.py runserver
```

API is now available at: `http://127.0.0.1:8000/`

---

## Authentication

This project uses **JWT (JSON Web Tokens)** for authentication.

### Login

```
POST /api/auth/login/
```

**Request body:**
```json
{
  "email": "admin@finance.com",
  "password": "admin123"
}
```

**Response:**
```json
{
  "access": "<access_token>",
  "refresh": "<refresh_token>",
  "user": { "id": 1, "email": "...", "role": "admin", ... }
}
```

Include the token in all subsequent requests:
```
Authorization: Bearer <access_token>
```

### Refresh Token

```
POST /api/auth/refresh/
Body: { "refresh": "<refresh_token>" }
```

---

## Role Model

| Role     | Permissions                                                    |
|----------|----------------------------------------------------------------|
| Viewer   | Read-only access to transactions and basic dashboard summary   |
| Analyst  | Read + Create transactions; access full analytics              |
| Admin    | Full access — create, update, delete transactions + manage users |

---

## API Reference

### Auth

| Method | Endpoint               | Access      | Description           |
|--------|------------------------|-------------|-----------------------|
| POST   | `/api/auth/login/`     | Public      | Login, get JWT tokens |
| POST   | `/api/auth/refresh/`   | Public      | Refresh access token  |

---

### Users

| Method | Endpoint             | Access   | Description                      |
|--------|----------------------|----------|----------------------------------|
| GET    | `/api/users/me/`     | All      | Get current user profile         |
| GET    | `/api/users/`        | Admin    | List all users                   |
| POST   | `/api/users/`        | Admin    | Create a new user                |
| GET    | `/api/users/<id>/`   | Admin    | Get user by ID                   |
| PATCH  | `/api/users/<id>/`   | Admin    | Update user role or status       |
| DELETE | `/api/users/<id>/`   | Admin    | Deactivate a user (soft delete)  |

**Create user body:**
```json
{
  "email": "new@example.com",
  "full_name": "New User",
  "password": "pass123",
  "role": "analyst"
}
```

---

### Financial Records (Transactions)

| Method | Endpoint                        | Access           | Description                    |
|--------|---------------------------------|------------------|--------------------------------|
| GET    | `/api/finance/transactions/`    | All              | List transactions (filterable) |
| POST   | `/api/finance/transactions/`    | Analyst + Admin  | Create a transaction           |
| GET    | `/api/finance/transactions/<id>/` | All            | Get transaction by ID          |
| PATCH  | `/api/finance/transactions/<id>/` | Admin only     | Update a transaction           |
| DELETE | `/api/finance/transactions/<id>/` | Admin only     | Soft delete a transaction      |

**Create transaction body:**
```json
{
  "amount": 1500.00,
  "type": "income",
  "category": "salary",
  "date": "2026-04-01",
  "notes": "April salary"
}
```

**Valid values:**
- `type`: `income`, `expense`
- `category`: `salary`, `investment`, `food`, `transport`, `utilities`, `entertainment`, `healthcare`, `rent`, `tax`, `other`

**Filtering (query params):**
```
GET /api/finance/transactions/?type=expense
GET /api/finance/transactions/?category=food
GET /api/finance/transactions/?date_from=2026-01-01&date_to=2026-03-31
GET /api/finance/transactions/?amount_min=100&amount_max=500
GET /api/finance/transactions/?ordering=-amount
```

---

### Dashboard & Analytics

| Method | Endpoint                            | Access           | Description                        |
|--------|-------------------------------------|------------------|------------------------------------|
| GET    | `/api/dashboard/summary/`           | All              | Total income, expense, net balance |
| GET    | `/api/dashboard/trends/monthly/`    | Analyst + Admin  | Monthly income vs expense trend    |
| GET    | `/api/dashboard/trends/weekly/`     | Analyst + Admin  | Weekly trend (last 8 weeks)        |
| GET    | `/api/dashboard/categories/`        | Analyst + Admin  | Category-wise breakdown            |

**Summary response (Viewer):**
```json
{
  "total_income": 11300.00,
  "total_expense": 3595.00,
  "net_balance": 7705.00
}
```

**Summary response (Analyst/Admin)** includes additionally:
- `category_totals` — income/expense per category
- `recent_activity` — last 5 transactions

**Category breakdown query param:**
```
GET /api/dashboard/categories/?type=expense
```

---

## Validation & Error Handling

- Missing required fields return `400 Bad Request` with field-level error messages
- Invalid enum values (type, category) return descriptive errors
- Negative or zero amounts are rejected
- Duplicate email on user creation returns a clear error
- Inactive users are blocked at the permission layer
- Role violations return `403 Forbidden` with a reason message
- All responses use appropriate HTTP status codes: `200`, `201`, `400`, `401`, `403`, `404`

---

## Assumptions Made

1. **Soft delete** is used for both users (deactivate) and transactions (`is_deleted` flag) to preserve data history.
2. **Analysts can create** transactions but cannot modify or delete them — they are data contributors, not data managers.
3. **Viewers** get a simplified dashboard summary (totals only) without category breakdowns or trends, as those are considered analytical features.
4. **JWT tokens** are used instead of session auth for stateless, API-first design.
5. **SQLite** is used as the database — suitable for development and assessment. For production, PostgreSQL would be preferred.
6. The `category` field uses a predefined set of choices. New categories can be added by extending the `Category` enum in `finance/models.py`.

---

## Optional Enhancements Implemented

- ✅ JWT Authentication (token + refresh)
- ✅ Pagination (10 records per page via DRF default)
- ✅ Soft delete for transactions and users
- ✅ Filtering by date range, category, type, and amount
- ✅ Ordering support (`?ordering=-date`, `?ordering=amount`)
- ✅ Seed data script for easy testing
- ✅ Django Admin interface available at `/admin/`

---

## Running Django Admin

```bash
python manage.py createsuperuser
# or use the seeded admin@finance.com / admin123 after: python manage.py seed_data
```

Visit: `http://127.0.0.1:8000/admin/`
