# Stack Profile: Django 5 + React 19

## Source Stack
- Language: Any
- Framework: Any
- Database: PostgreSQL / MySQL / SQLite
- Frontend: Any (server-rendered or SPA)

## Target Stack

### Backend: Django 5.1 + Django REST Framework
- Python 3.12+
- **Project structure**:
  ```
  project/
  ├── config/              ← settings, urls, wsgi
  ├── apps/
  │   ├── auth/            ← custom auth app
  │   ├── users/
  │   ├── products/
  │   └── orders/
  ├── core/                ← shared: permissions, pagination, exceptions
  └── tests/
  ```
- **Models**: `apps/{module}/models.py` — Django ORM, `managed = False` for existing tables
- **Serializers**: `apps/{module}/serializers.py` — DRF ModelSerializer
- **Views**: `apps/{module}/views.py` — DRF ViewSets or APIView
- **URLs**: `apps/{module}/urls.py`, prefix `/api/v1/`
- **Auth**: `djangorestframework-simplejwt` (JWT)
- **Tests**: pytest + pytest-django, `tests/{module}/`
- **API response**: DRF default format with custom renderer if needed
- **No new migrations for existing tables** — use `managed = False` or `inspectdb`

### Frontend: React 19 + Vite
- TypeScript strict mode
- **React Router v7** for routing
- **Styling**: Tailwind CSS v4
- **State**: Zustand
- **Forms**: React Hook Form + Zod
- **API**: Axios instance with interceptors
- **File structure**:
  ```
  src/
  ├── pages/
  ├── components/
  ├── hooks/
  ├── lib/
  │   ├── api.ts
  │   └── auth.ts
  ├── stores/
  └── types/
  ```

### Conventions
- **Python**: ruff for linting/formatting, type hints everywhere
- **TypeScript**: ESLint + Prettier
- **Naming**: snake_case Python, camelCase TypeScript, kebab-case routes
- **Pagination**: LimitOffsetPagination default, CursorPagination for feeds
