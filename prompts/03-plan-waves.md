# Phase 3: Plan Waves

## Session type: SAME session as Phase 2 (after human confirms modules)
## Context budget: SMALL — only reads MODULES-DISCOVERED.md

## Input
1. `migration/legacy/MODULES-DISCOVERED.md` — confirmed module list with dependencies
2. `skills/migration-toolkit/templates/wave-plan.md` — template

## When to run
After user confirms module boundaries from Phase 2. This step groups modules into waves.

## Tasks

### Step 1: Build dependency graph
From MODULES-DISCOVERED.md, extract:
- Module name
- Its dependencies (which modules it requires)
- Its complexity

### Step 2: Assign waves using topological sort

**Wave assignment rules:**
- Wave 1: Modules with ZERO dependencies (foundation)
- Wave 2: Modules that depend ONLY on Wave 1 modules
- Wave 3: Modules that depend on Wave 1 + Wave 2 modules
- Continue until all modules are assigned
- **Max 6-8 modules per wave** — if a wave has more, split by sub-domain

**Special rules for large projects (15+ modules):**
- Auth/Permissions/Settings always Wave 1
- Master data CRUD (Users, Products, Contacts) always Wave 2
- Transaction modules (Orders, Invoices) Wave 3+
- Reporting/Dashboard always last wave
- Admin panel always last wave

### Step 3: Define wave gates

For each wave, define:
- **Gate criteria**: what must be true before starting next wave
- **Shared contracts to define**: what interfaces this wave establishes for later waves
- **Verification scope**: which endpoints to test

### Step 4: Output

1. Create `migration/WAVE-PLAN.md` from template, filled with actual modules
2. Update `migration/MIGRATION-PLAN.md` — add wave summary
3. Create `migration/shared/contracts.md` — empty template, will be filled after each wave

### Step 5: Present to user

Show wave plan summary:
```
Wave 1 (Foundation): Auth, Permissions, Settings — 3 modules, ~12 features
Wave 2 (Master Data): Users, Products, Contacts, Warehouses — 4 modules, ~28 features  
Wave 3 (Transactions): Sales, Purchase, Inventory — 3 modules, ~35 features
Wave 4 (Financial): Invoicing, Payments, Accounting — 3 modules, ~25 features
Wave 5 (Reporting): Reports, Dashboard, Admin — 3 modules, ~20 features

Estimated sessions: ~80 isolated sessions across all phases
```

Ask user to confirm or adjust wave assignments.

## RULES

- **Do NOT start Phase 5 until waves are confirmed**
- **Foundation wave MUST be small** (3-5 modules max) — it blocks everything
- **Parallel audit is fine** — you can audit modules from different waves simultaneously
- **Parallel build within a wave is fine** — modules in the same wave have no mutual dependencies
- **Sequential between waves for build/verify** — Wave N must verify before Wave N+1 builds
- **Audit ALL modules upfront is OK** — auditing doesn't depend on build order

## Optimization: Parallel audit

Even though build must follow wave order, audit can happen for ALL modules in parallel:
```
Day 1-3: Audit Wave 1 + Wave 2 + Wave 3 + Wave 4 + Wave 5 (all in parallel)
Day 3-4: Spec Wave 1
Day 4-5: Build Wave 1
Day 5:   Verify Wave 1 → Gate check
Day 5-6: Spec Wave 2 (while Wave 1 verified)
Day 6-7: Build Wave 2
...
```

This maximizes throughput: auditing is read-only and can happen in any order.
