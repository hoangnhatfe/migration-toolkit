# Phase 10: Verify Module — {{MODULE_NAME}}

## Session type: ISOLATED
## Context budget: SMALL

## Input
1. `migration/specs/{{MODULE_NAME}}-spec.md` — expected behavior
2. `migration/progress/checklist.json` — features to verify
3. Old system running at: `{{OLD_BASE_URL}}` (e.g., http://localhost:8000)
4. New system running at: `{{NEW_BASE_URL}}` (e.g., http://localhost:8001)

## Tasks

Compare old system vs new system for every endpoint in the module. Log ALL discrepancies.

### Step 1: Prepare test data
- Use the SAME database (or a copy) for both old and new
- Or: seed identical test data in both systems

### Step 2: Verify each endpoint

For EACH endpoint in the spec:

```
1. Call OLD system:
   - Request: {{method}} {{old_url}} with test input
   - Record: status code, response body, headers

2. Call NEW system:
   - Request: {{method}} {{new_url}} with SAME test input
   - Record: status code, response body, headers

3. Compare:
   - Status code match?
   - Response structure match? (field names, types)
   - Response VALUES match? (accept different format if data is correct)
   - Side effects match? (email sent? file created? DB row updated?)

4. Log result
```

### Step 3: Test cases per endpoint
At minimum:
- **Happy path**: valid input, authenticated user
- **Unauthenticated**: no token -> expect 401
- **Invalid input**: bad data -> expect 422 (similar validation errors)
- **Not found**: wrong ID -> expect 404
- **Unauthorized**: wrong role -> expect 403 (if applicable)

### Step 4: Classify discrepancies

| Level | Meaning | Action |
|---|---|---|
| MATCH | Old and new behave identically | Pass |
| ACCEPTABLE | Minor format diff, same data | Pass with note |
| INTENTIONAL | Spec says to change this behavior | Pass — was a deliberate change |
| MISMATCH | Different behavior, not intentional | Fail — needs fix |
| MISSING | Endpoint/feature not implemented | Fail — go back to Build |
| REGRESSION | New system errors where old worked | Critical — fix immediately |

### Step 5: Output

`migration/progress/verify-log.md` — append section:

```markdown
## Module: {{MODULE_NAME}} — Verified {{DATE}}

### Summary
- Endpoints tested: X
- MATCH: X
- ACCEPTABLE: X
- INTENTIONAL: X
- MISMATCH: X
- MISSING: X
- REGRESSION: X
- **Parity score: XX%**

### Details

#### POST /api/v1/auth/login
- Status: MATCH
- Old: 200, {token, user}
- New: 200, {data: {token, user}, message: "Success"}
- Note: Response wrapped in {data} — ACCEPTABLE per new API convention

#### GET /api/v1/users/:id
- Status: MISMATCH
- Old: returns `created_at` as "2024-01-15 10:30:00"
- New: returns `created_at` as "2024-01-15T10:30:00.000Z"
- Action: Check if consumers depend on format. Likely ACCEPTABLE.

#### DELETE /api/v1/products/:id
- Status: MISSING
- Note: Endpoint not implemented in new system
- Action: Go back to Build phase for this feature
```

Update `migration/progress/checklist.json`:
- `"verified": true` for features that pass (MATCH / ACCEPTABLE / INTENTIONAL)
- `"verified": false` + notes for MISMATCH / MISSING / REGRESSION

## When is a module "done"?

- Parity score >= 90%: Module passed
- Parity score 70-89%: Review mismatches, fix critical ones, accept minor ones
- Parity score < 70%: Module needs significant rework — re-run Build for failing features

## Automated verification (if script is available)

```bash
python3 skills/migration-toolkit/scripts/verify_parity.py \
  --old {{OLD_BASE_URL}} \
  --new {{NEW_BASE_URL}} \
  --spec migration/specs/{{MODULE_NAME}}-spec.md \
  --output migration/progress/verify-log.md
```

## RULES

- **Test on the SAME data** — different data = false failure
- **Do not fix code during a verify session** — only log. Fix in a separate Build session
- **Log ALL discrepancies** — even small ones. Let the human decide if they are acceptable or not
- **Verify side effects too** — check DB after mutation, check email sent
