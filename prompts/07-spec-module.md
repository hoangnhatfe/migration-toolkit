# Phase 7: Spec Module — {{MODULE_NAME}}

## Session type: ISOLATED
## Context budget: SMALL — only read audit doc + DB schema

## Input (ONLY read these files)
1. `migration/legacy/modules/{{MODULE_NAME}}.md` — audit output
2. `migration/legacy/DB-SCHEMA.md` — only related tables
3. `migration/shared/types.md` — shared enums, constants (if any)
4. `migration/STACK-PROFILE.md` — ONLY read to know the API response format, do NOT read to decide logic

## DO NOT READ
- Legacy source code — ABSOLUTELY NOT
- Specs of other modules (unless a shared type is needed)
- Stack profile details (not needed at this step — spec is stack-neutral)

## Tasks

Convert the audit document into a stack-neutral technical spec. The spec describes WHAT (behavior), NOT HOW (implementation).

### Step 1: Data Models
From audit -> tables used, write data model specification:
- Model name (PascalCase, singular)
- Fields: name, type, constraints
- Relationships: 1-N, N-N, 1-1
- Clearly note: "existing table: {{table_name}}" -> the build agent will know NOT to create a migration

### Step 2: Endpoints
For EACH feature in the audit, write an endpoint spec:
- Method + URL (RESTful convention)
- Auth requirement + roles
- Input format (JSON)
- Validation rules (from audit)
- Logic steps (natural language, step-by-step)
- Success response (with example JSON)
- Error responses (status code + condition + body)
- Side effects (email, file, event)
- Rate limiting (if noted in audit)

### Step 3: Non-endpoint features
- Background jobs / queues
- Scheduled tasks
- Event listeners
- File uploads (accepted types, max size, storage)

### Step 4: Frontend pages (if applicable)
For each view/page in the audit:
- URL path
- Type (list, detail, form, dashboard)
- Data source (which endpoint)
- Interactive elements (forms, filters, pagination, modals)
- Auth required?

### Step 5: Migration notes
- Legacy quirks to keep (intentional weird behavior)
- Legacy bugs NOT to keep (document but mark "skip in new")
- Performance notes (N+1 queries, slow searches)

### Output
1. Write file: `migration/specs/{{MODULE_NAME}}-spec.md` (following the template)
2. Update `migration/progress/checklist.json`: set `"specced": true` for all features
3. If new shared types are discovered -> update `migration/shared/types.md`

## RULES

- **Stack-neutral** — do NOT mention Laravel, Django, React, etc. Write "hash password" NOT "bcrypt" or "Hash::make"
- **More complete than audit** — spec must have enough info to BUILD without asking further questions
- **JSON examples** — every endpoint must have an example request + response
- **Clear validation** — "required, string, max 255" NOT "validate the input"
- **If audit is missing info** -> write under Migration Notes "AUDIT GAP: need to re-audit feature X"

## Self-check checklist

- [ ] Each feature in the audit has a corresponding endpoint spec?
- [ ] Each endpoint has an example request + response JSON?
- [ ] Validation rules are complete for every field?
- [ ] All side effects are documented?
- [ ] Relationships between models are clear?
- [ ] Frontend pages map to the correct endpoints?
- [ ] No framework-specific language is used?
