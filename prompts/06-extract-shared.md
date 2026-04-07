# Phase 6: Extract Shared Logic

## Session type: ISOLATED
## Context budget: MEDIUM — reads all module audits (but not source code)

## When to run
After ALL modules in the current wave have been audited (Phase 5 complete for the wave).
Run ONCE per wave, BEFORE Phase 7 (Spec).

## Input
1. All `migration/legacy/modules/*.md` files for the current wave
2. `migration/legacy/DB-SCHEMA.md`
3. `migration/shared/contracts.md` (from previous waves, if any)
4. `migration/shared/types.md` (if exists)

## Tasks

### Step 1: Identify shared patterns across modules

Read all audit files for this wave. Look for:

**Shared data types / enums:**
- Status fields that appear in multiple modules (e.g., "active/inactive/archived")
- Currency codes, country codes, unit types
- Common input formats (phone, address, money)

**Shared business logic:**
- Permission checking patterns
- Approval workflows (draft → pending → approved → rejected)
- Audit logging (who changed what, when)
- Soft delete patterns
- Multi-tenant data filtering
- Pagination patterns
- File upload handling
- Notification dispatch

**Shared models:**
- User model referenced by many modules
- Company/Tenant model
- Settings/Config model

### Step 2: Document shared types

Update `migration/shared/types.md`:

```markdown
## Enums

### OrderStatus
- draft
- pending
- confirmed  
- shipped
- delivered
- cancelled
- returned

### PaymentStatus
- pending
- paid
- partial
- refunded
- failed

## Value Objects

### Money
- amount: decimal(15,2)
- currency: string(3) — ISO 4217

### Address
- line1: string(255)
- line2: string(255), nullable
- city: string(100)
- state: string(100)
- postal_code: string(20)
- country: string(2) — ISO 3166-1 alpha-2
```

### Step 3: Document shared behaviors

Create or update `migration/shared/behaviors.md`:

```markdown
## Soft Delete
- Modules using: Products, Users, Orders
- Pattern: `deleted_at` timestamp column, null = active
- Queries must filter by `deleted_at IS NULL` by default

## Audit Log
- Modules using: Orders, Inventory, Payments
- Pattern: `audit_logs` table with user_id, action, model, old_values, new_values
- Triggered on: create, update, delete

## Approval Workflow
- Modules using: Purchase Orders, Expenses, Leave Requests
- States: draft → submitted → approved/rejected
- Approver determined by: role hierarchy + amount thresholds
```

### Step 4: Update shared contracts

Update `migration/shared/contracts.md` with interfaces established by previous waves:

For each module that provides services to others:
- What models are available
- What service methods can be called
- What events are emitted
- What API endpoints exist

### Output
1. `migration/shared/types.md` — updated with all shared types
2. `migration/shared/behaviors.md` — shared patterns across modules
3. `migration/shared/contracts.md` — updated with current wave's interfaces

## RULES

- **Do NOT read legacy source code** — work only from audit files
- **Only extract truly shared logic** — if only 1 module uses it, it's not shared
- **Be specific** — "approval workflow" is too vague. Document exact states, transitions, conditions
- **This is input for Phase 7** — specs will reference these shared definitions instead of duplicating them
