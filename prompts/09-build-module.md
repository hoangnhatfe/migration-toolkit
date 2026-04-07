# Phase 9: Build Module — {{MODULE_NAME}}

## Session type: ISOLATED
## Context budget: SMALL — spec + stack profile

## Input (ONLY read these files)
1. `migration/specs/{{MODULE_NAME}}-spec.md` — WHAT to build
2. `migration/STACK-PROFILE.md` — HOW to build (framework conventions)
3. `migration/shared/types.md` — shared types/enums
4. `migration/progress/checklist.json` — to know which features need building

## DO NOT READ
- Legacy source code — ABSOLUTELY NOT
- Audit files — already distilled into the spec
- Source code of other modules (unless importing a shared model)

## Target project paths
- Backend: `{{BACKEND_PROJECT_PATH}}`
- Frontend: `{{FRONTEND_PROJECT_PATH}}`

## Tasks

Implement the spec into the target project. Each endpoint spec -> production-ready code + test.

### Step 1: Models / Entities
- Read the Data Models section in the spec
- Create an ORM model/entity for each table
- Map the correct existing table name + columns
- Define relationships
- **Do NOT create migrations for existing tables** (only create if a new column is needed)

### Step 2: Backend — Endpoint by endpoint
For EACH endpoint in the spec:

1. **Route/URL registration**
2. **Request validation** (FormRequest / Schema / DTO — depends on stack)
3. **Controller/Handler method** — translate logic steps from spec into code
4. **Response formatting** (Resource / Serializer / Response class)
5. **Middleware** (auth, rate limit — as spec defines)
6. **Test** — at minimum:
   - Happy path (valid input -> expected output)
   - Auth required -> 401 without token
   - Validation -> 422 with invalid input
   - Authorization -> 403 wrong role
   - Edge case (if spec notes any)

### Step 3: Side effects
- Email: create mail class/template if spec notes it
- File upload: configure storage
- Events/listeners: wire up
- Background jobs: create job classes

### Step 4: Frontend (if applicable)
For each page in the spec:

1. **Page component** — layout, data fetching
2. **Sub-components** — forms, tables, cards, modals
3. **API integration** — call the correct endpoint, handle loading/error
4. **Form validation** — client-side validation matching spec rules
5. **Auth guard** — route protection if needed

### Step 5: Update progress
- Update `migration/progress/checklist.json`:
  - `"built_backend": true` for each feature once backend is done
  - `"built_frontend": true` for each feature once frontend is done
  - `"tested": true` when tests pass

## RULES

- **Spec is the source of truth** — code MUST match spec exactly
- **If spec is ambiguous** -> write to `migration/progress/verify-log.md` under "## Build Questions" then implement best guess. Do NOT stop.
- **Follow STACK-PROFILE conventions** — file structure, naming, formatting
- **Every code file must have a purpose** — do not create empty files, placeholder classes
- **Test every endpoint** — do not skip tests. A minimal test is better than no test
- **Do not optimize prematurely** — correct behavior first, optimize later
- **Do not add features** — implement EXACTLY what the spec says, nothing more

## Self-check checklist

- [ ] Every endpoint in the spec has been implemented?
- [ ] Every endpoint has a test?
- [ ] Validation rules match the spec?
- [ ] Response format matches STACK-PROFILE convention?
- [ ] Side effects (email, file, events) have been wired?
- [ ] Frontend pages render the correct data from the API?
- [ ] Forms validate on the client side?
- [ ] Auth/authorization works correctly?
- [ ] checklist.json has been updated?
