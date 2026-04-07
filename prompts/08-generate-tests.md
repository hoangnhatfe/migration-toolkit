# Phase 8: Generate Tests from Spec (TDD)

## Session type: ISOLATED (1 session per module)
## Context budget: SMALL — spec + stack profile only

## Input (ONLY read these files)
1. `migration/specs/{{MODULE_NAME}}-spec.md` — endpoint definitions
2. `migration/STACK-PROFILE.md` — target framework test conventions
3. `migration/shared/types.md` — shared types/enums
4. `migration/legacy/api-samples/{{MODULE_NAME}}/` — real API responses from legacy (if captured in Phase 4)

## When to run
After Phase 7 (Spec), BEFORE Phase 9 (Build). Tests are written first — code comes after.

## Purpose

Write failing tests that define the acceptance criteria for each endpoint. When Phase 9 (Build) makes all tests pass, the module is done. Tests replace manual checklists as the source of truth for completeness.

## Tasks

### Step 1: Generate backend API tests

For EACH endpoint in the spec, write test cases:

**Required test cases per endpoint:**

```
1. HAPPY PATH
   - Valid input, authenticated user (if required)
   - Assert: correct status code
   - Assert: response body matches spec's JSON example
   - Assert: response structure (all fields present, correct types)

2. AUTHENTICATION
   - No auth token → 401
   - Expired token → 401
   - (Skip if endpoint is public)

3. AUTHORIZATION
   - Wrong role → 403
   - Other user's resource → 403 or 404
   - (Skip if no role restrictions)

4. VALIDATION (one test per field)
   - Missing required field → 422 + error message for that field
   - Invalid type (string where int expected) → 422
   - Exceeds max length → 422
   - Fails unique constraint → 422
   - Custom validation rules from spec → 422

5. NOT FOUND
   - Non-existent ID → 404
   - (Skip for create/list endpoints)

6. EDGE CASES (from spec's edge cases section)
   - Empty list → 200 with empty array
   - Pagination boundary → correct page count
   - Concurrent modification → appropriate handling
   - Rate limiting → 429

7. SIDE EFFECTS
   - After POST: verify DB row created
   - After PUT: verify DB row updated
   - After DELETE: verify DB row deleted/soft-deleted
   - Email sent: verify mail was queued (mock mail driver)
   - Event fired: verify event dispatched
```

### Step 2: Generate E2E tests (if frontend is in scope)

For each critical user flow (from spec or Phase 4 captures):

```
1. NAVIGATION
   - Page loads without errors
   - Correct title/heading
   - Navigation links work

2. FORM SUBMISSION
   - Fill valid data → success message/redirect
   - Fill invalid data → validation errors shown inline
   - Submit empty form → required field errors

3. DATA DISPLAY
   - List page shows correct items
   - Detail page shows correct fields
   - Pagination works
   - Search/filter works

4. AUTH FLOWS
   - Unauthenticated user → redirected to login
   - Login → redirected to dashboard
   - Wrong credentials → error message
```

### Step 3: Test file structure

Follow STACK-PROFILE.md conventions. Example for Laravel:

```
tests/Feature/Api/V1/
├── Auth/
│   ├── LoginTest.php
│   ├── RegisterTest.php
│   └── ForgotPasswordTest.php
├── Users/
│   ├── ListUsersTest.php
│   ├── ShowUserTest.php
│   ├── UpdateUserTest.php
│   └── DeleteUserTest.php
└── ...
```

Example for Django + pytest:

```
tests/
├── auth/
│   ├── test_login.py
│   ├── test_register.py
│   └── test_forgot_password.py
├── users/
│   ├── test_list_users.py
│   └── ...
```

### Step 4: Test data factories/fixtures

Create test data setup for each module:
- Factory/fixture for the module's primary model
- Related model factories (e.g., User factory for any auth-required test)
- Seed data for specific scenarios (admin user, regular user, etc.)

### Step 5: Verify tests FAIL

Run the test suite. ALL tests should fail (no implementation exists yet).
- If any test passes → the test is wrong (testing nothing) or setup code is wrong
- Record test count in `progress/checklist.json`

## Output

1. Test files in the target project test directory
2. Factory/fixture files
3. Update `migration/progress/checklist.json`:
   - Add `"tests_written": true` for each feature
   - Record total test count per module

## Test naming convention

Tests should read like spec requirements:

```
// Good — reads like a spec
test_login_returns_token_and_user_on_valid_credentials()
test_login_returns_401_on_invalid_password()
test_login_returns_429_after_5_failed_attempts_in_30_minutes()
test_register_sends_welcome_email()
test_register_creates_default_user_settings()

// Bad — too vague
test_login_works()
test_login_fails()
test_register()
```

## RULES

- **Every endpoint in spec = at least 3 tests** (happy path + auth + validation)
- **Tests must be runnable independently** — no test depends on another test's state
- **Use database transactions** — rollback after each test, no state leaks
- **Mock external services** — email, payment, file storage. Do NOT mock the database.
- **Do not write implementation code** — only tests. Phase 9 writes the implementation.
- **If spec lacks detail for a test case** → write the test with a `// TODO: verify expected value with spec` comment and log to verify-log.md
- **Use real API samples from Phase 4** when available — assert that new system returns equivalent data

## Why TDD for migration?

1. **Tests ARE the acceptance criteria** — no ambiguity about "is this feature done?"
2. **Catch regressions early** — building module 15 doesn't break module 3
3. **Agent self-verification** — agent runs tests after each endpoint, no human needed per-endpoint
4. **Living documentation** — tests describe expected behavior better than any doc
5. **Confidence for refactoring** — can safely optimize after initial implementation
