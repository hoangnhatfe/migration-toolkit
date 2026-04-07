# Phase 5: Audit Module — {{MODULE_NAME}}

## Session type: ISOLATED (1 session per module)
## Context budget: ONLY read files belonging to this module

## Input
- `migration/legacy/MODULES-DISCOVERED.md` -> section for {{MODULE_NAME}} (to know which files to read)
- `migration/legacy/DB-SCHEMA.md` -> only related tables
- Source code files listed in MODULES-DISCOVERED for this module

## Tasks

Read every source code file of the module thoroughly -> document EVERY feature, business rule, edge case.

### Step 1: Read source files
Read EACH file (controller, model, service, view, helper) belonging to the module.
For each file, note:
- Public methods = features / endpoints
- Private methods = internal logic (still needs documentation)
- Validation rules (both explicit and implicit)
- Database queries (raw SQL, ORM calls)
- Side effects (email, file upload, external API call, session/cookie manipulation)
- Error handling (try/catch, redirects, error messages)

### Step 2: Document each feature
Following the template `skills/migration-toolkit/templates/module-audit.md`:
- What: describe from the user's perspective (not the code's)
- Input: what data goes in (form fields, URL params, headers)
- Logic: step-by-step business logic (natural language, do NOT copy code)
- Output: what the user sees / what the API returns
- Validation: all rules (required, min, max, unique, custom)
- Side effects: email, notification, file, log, external call
- Edge cases: null handling, race conditions, error paths

### Step 3: Business rules
Compile rules across the module:
- Authorization: who can do what
- Data visibility: what data does user A see
- Constraints: limits, quotas, locks
- Workflows: state machines, multi-step processes

### Step 4: Dependencies
- Models/services from OTHER modules that this module calls
- What this module provides to other modules
- Shared helpers/utilities

### Step 5: Output
1. Write file: `migration/legacy/modules/{{MODULE_NAME}}.md` (following the template)
2. Update `migration/progress/checklist.json`:
   - Add each discovered feature to the module
   - Set `"audited": true` for all features
3. Update `migration/legacy/INVENTORY.md` — add this module's features

## RULES

- **Read EVERY line of code** — do not skim. A single if/else line may contain an important business rule
- **Document behavior, not code** — write "check if user has admin permission" NOT "if($user->role === 'admin')"
- **Do not miss validation** — legacy code often has hidden validation (in models, middleware, database constraints)
- **Record quirks** — if the legacy code does something strange, document it. It may be a bug, it may be a feature
- **If you do not understand the logic** -> write it under "Open Questions", do NOT guess

## Self-check checklist before finishing

- [ ] Every route of the module has been documented?
- [ ] Every database query has been understood and recorded?
- [ ] All side effects have been listed?
- [ ] Validation rules are complete?
- [ ] Edge cases / error paths have been recorded?
- [ ] Cross-module dependencies have been listed?
- [ ] Open questions have been recorded if any?
