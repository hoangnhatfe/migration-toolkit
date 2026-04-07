# Stack Profile: Laravel 12 + Next.js 15

## Source Stack
- Language: PHP (any version)
- Framework: Custom MVC / CodeIgniter / CakePHP / raw PHP
- Database: MySQL / MariaDB
- Auth: Session-based (likely)
- Frontend: Server-rendered (Blade, Twig, raw PHP templates)

## Target Stack

### Backend: Laravel 12 (API only — no Blade views)
- PHP 8.3+
- **Routing**: `routes/api.php`, prefix `/api/v1/`
- **Controllers**: `app/Http/Controllers/Api/V1/{Module}/`
- **Requests**: `app/Http/Requests/{Module}/` — FormRequest for validation
- **Resources**: `app/Http/Resources/{Module}/` — API Resource for response shaping
- **Models**: `app/Models/` — Eloquent, map to EXISTING tables
- **Auth**: Laravel Sanctum (API tokens)
- **Tests**: `tests/Feature/Api/V1/{Module}/` — PHPUnit
- **No new migrations for existing columns** — only add if spec requires new fields
- **API Documentation**: OpenAPI 3.1 + Scalar UI
  - Use `dedoc/scramble` or `knuckleswtf/scribe` to auto-generate OpenAPI spec from code
  - Scalar UI served at `/docs` (replaces Swagger UI)
  - Install: `composer require dedoc/scramble` + publish config
  - Every controller action must have proper PHPDoc annotations for auto-generation:
    ```php
    /**
     * @response 200 {
     *   "data": {"id": 1, "email": "user@example.com"},
     *   "message": "Success"
     * }
     */
    ```
  - OpenAPI JSON available at `/docs/api.json` — used by frontend for type generation
  - Group endpoints by module tags matching the module structure
- **API response format**:
  ```json
  {
    "data": { ... },
    "meta": { "pagination": { ... } },
    "message": "Success"
  }
  ```
  Error:
  ```json
  {
    "message": "Validation failed",
    "errors": { "field": ["error message"] }
  }
  ```

### Frontend: Next.js 15 (App Router)
- TypeScript strict mode
- **App Router**: `app/(routes)/` — NOT pages router
- **Server Components** by default, `'use client'` only when needed (forms, interactivity)
- **Data fetching**: TanStack Query (React Query) v5 for all API calls
  - Server-side prefetching via `HydrationBoundary` + `dehydrate()` in Server Components
  - Client-side: `useQuery`, `useMutation`, `useInfiniteQuery`
  - Query key convention: `[module, action, params]` e.g. `['products', 'list', { page: 1 }]`
  - Automatic cache invalidation after mutations via `queryClient.invalidateQueries`
  - Stale time / gc time configured per module (aggressive for lists, relaxed for static data)
  - Optimistic updates for create/update/delete operations
  - Custom query hooks per module in `lib/queries/{module}.ts`
  - No raw `fetch()` or Axios for data operations — all API calls go through TanStack Query
- **UI Components**: shadcn/ui
  - Install components on-demand: `npx shadcn@latest add button card table dialog ...`
  - Components live in `components/ui/` — customized via Tailwind, never modified directly
  - Use shadcn DataTable for list pages (built on TanStack Table)
  - Use shadcn Form (wraps React Hook Form) for all forms
  - Use shadcn Sheet/Dialog for modals, Sonner for toast notifications
  - Use shadcn Sidebar for dashboard layout
  - Theme: CSS variables in `app/globals.css`, supports light/dark mode
- **Styling**: Tailwind CSS v4
- **State**: TanStack Query for server state, Zustand only for pure client state (UI toggles, modals)
- **Forms**: shadcn Form + React Hook Form + Zod validation
- **Auth**: JWT stored in httpOnly cookie, middleware for route protection
- **Type generation**: Auto-generate TypeScript types from Laravel OpenAPI spec
  - Use `openapi-typescript` to generate types from `/docs/api.json`
  - Script: `npx openapi-typescript http://localhost:8000/docs/api.json -o lib/types/api.d.ts`
  - Run after backend changes to keep frontend types in sync
- **File structure**:
  ```
  app/
  ├── (auth)/login/page.tsx
  ├── (auth)/register/page.tsx
  ├── (dashboard)/
  │   ├── layout.tsx               ← shadcn Sidebar layout
  │   ├── page.tsx
  │   ├── products/
  │   │   ├── page.tsx             ← list (shadcn DataTable + useQuery)
  │   │   ├── [id]/page.tsx        ← detail (useQuery)
  │   │   └── new/page.tsx         ← create (shadcn Form + useMutation)
  │   └── orders/...
  ├── api/                          ← BFF endpoints if needed
  ├── components/
  │   ├── ui/                       ← shadcn components (auto-generated)
  │   └── {module}/                 ← module-specific composite components
  ├── lib/
  │   ├── api.ts                    ← API client (fetch wrapper, base URL, auth headers)
  │   ├── auth.ts                   ← Auth helpers
  │   ├── query-client.ts           ← TanStack QueryClient provider + config
  │   ├── queries/                  ← Custom query hooks per module
  │   │   ├── use-products.ts
  │   │   ├── use-orders.ts
  │   │   └── ...
  │   └── types/
  │       └── api.d.ts              ← Auto-generated from OpenAPI spec
  └── providers/
      └── query-provider.tsx        ← TanStack QueryClientProvider wrapper
  ```

### Conventions
- **PHP**: PSR-12, strict types declared in every file
- **TypeScript**: ESLint + Prettier, no `any` types
- **Naming**: 
  - Laravel: PascalCase models, camelCase methods, snake_case DB columns
  - Next.js: PascalCase components, camelCase functions, kebab-case routes
  - TanStack Query hooks: `use{Model}s()` for list, `use{Model}(id)` for detail, `useCreate{Model}()` for mutation
- **Pagination**: cursor-based for large datasets, offset for admin panels. Use `useInfiniteQuery` for infinite scroll.
- **Error handling**: 
  - Laravel: custom exception handler, consistent JSON error format
  - Next.js: error.tsx boundaries per route segment + TanStack Query `onError` callbacks + Sonner toast for user-facing errors
- **API contract**:
  - Laravel serves OpenAPI spec at `/docs/api.json`
  - Frontend auto-generates types via `openapi-typescript`
  - Scalar UI at `/docs` for developer reference
  - Zero manual type duplication between backend and frontend
- **Environment**: 
  - Backend: `.env` with `APP_URL`, `DB_*`, `SANCTUM_STATEFUL_DOMAINS`
  - Frontend: `.env.local` with `NEXT_PUBLIC_API_URL`
- **Dependencies summary**:
  - Backend: `laravel/sanctum`, `dedoc/scramble` (OpenAPI + Scalar)
  - Frontend: `@tanstack/react-query`, `shadcn/ui`, `react-hook-form`, `zod`, `openapi-typescript` (dev)
