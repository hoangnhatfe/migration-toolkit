# Stack Profile: FastAPI + Nuxt 4

## Source Stack
- Language: Any
- Framework: Any
- Database: PostgreSQL / MySQL

## Target Stack

### Backend: FastAPI 0.115+
- Python 3.12+
- **Project structure**:
  ```
  app/
  ├── main.py
  ├── core/               ← config, security, deps
  ├── models/             ← SQLAlchemy 2.0 models
  ├── schemas/            ← Pydantic v2 schemas
  ├── api/
  │   └── v1/
  │       ├── auth.py
  │       ├── users.py
  │       └── products.py
  ├── services/           ← business logic
  └── tests/
  ```
- **ORM**: SQLAlchemy 2.0 async, map existing tables with `__table_args__ = {'autoload_with': engine}`
- **Validation**: Pydantic v2 schemas
- **Auth**: python-jose JWT
- **Tests**: pytest + httpx AsyncClient
- **API docs**: auto-generated OpenAPI at `/docs`

### Frontend: Nuxt 4
- TypeScript, Vue 3 Composition API
- **Auto-imports** enabled
- **Styling**: Tailwind CSS v4 or UnoCSS
- **State**: Pinia
- **Forms**: VeeValidate + Zod
- **API**: `useFetch()` / `$fetch()` composables

### Conventions
- **Python**: ruff, type hints, async everywhere
- **TypeScript**: ESLint + Prettier
- **Pagination**: cursor-based default
