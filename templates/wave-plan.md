# Wave Plan

> Project: {{PROJECT_NAME}}
> Total modules: {{COUNT}}
> Total waves: {{WAVE_COUNT}}

## Wave Execution Rules

1. **Complete all modules in a wave before starting the next wave**
2. **Verify wave N before building wave N+1** — foundation errors cascade
3. **Modules within the same wave can be audited/specced/built in parallel**
4. **Update shared contracts after each wave completes**
5. **Wave gate**: each wave must reach ≥90% parity score before proceeding

---

## Wave 1 — Foundation
**Goal**: Core infrastructure that everything else depends on.
**Gate criteria**: Auth works, permissions enforced, base models queryable.

| Order | Module | Complexity | Tables | Status |
|---|---|---|---|---|
| 1.1 | {{module}} | {{low/med/high}} | {{tables}} | pending |

**Wave 1 shared contracts to define:**
- User model + auth token interface
- Permission/role checking interface
- Base response format
- Error handling contract

---

## Wave 2 — Master Data
**Goal**: CRUD for all reference/master data entities.
**Depends on**: Wave 1 (auth, permissions)
**Gate criteria**: All master data CRUD works, relationships correct.

| Order | Module | Complexity | Tables | Status |
|---|---|---|---|---|
| 2.1 | {{module}} | {{low/med/high}} | {{tables}} | pending |

---

## Wave 3 — Transactions
**Goal**: Core business transaction modules.
**Depends on**: Wave 1 + Wave 2
**Gate criteria**: Transactions create/update/read correctly, cross-module references intact.

| Order | Module | Complexity | Tables | Status |
|---|---|---|---|---|
| 3.1 | {{module}} | {{low/med/high}} | {{tables}} | pending |

---

## Wave 4 — Financial / Processing
**Goal**: Modules that process or aggregate transaction data.
**Depends on**: Wave 1 + 2 + 3
**Gate criteria**: Calculations correct, financial data matches legacy.

| Order | Module | Complexity | Tables | Status |
|---|---|---|---|---|
| 4.1 | {{module}} | {{low/med/high}} | {{tables}} | pending |

---

## Wave 5 — Reporting / Admin
**Goal**: Read-heavy modules that aggregate across all others.
**Depends on**: All previous waves
**Gate criteria**: Reports match legacy output, dashboard data correct.

| Order | Module | Complexity | Tables | Status |
|---|---|---|---|---|
| 5.1 | {{module}} | {{low/med/high}} | {{tables}} | pending |

---

## Progress Summary

| Wave | Modules | Audited | Specced | Built | Verified | Status |
|---|---|---|---|---|---|---|
| 1 | {{n}} | 0 | 0 | 0 | 0 | pending |
| 2 | {{n}} | 0 | 0 | 0 | 0 | blocked |
| 3 | {{n}} | 0 | 0 | 0 | 0 | blocked |
| 4 | {{n}} | 0 | 0 | 0 | 0 | blocked |
| 5 | {{n}} | 0 | 0 | 0 | 0 | blocked |
