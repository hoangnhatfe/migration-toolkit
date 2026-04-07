---
name: migration-toolkit
description: >
  Stack-agnostic legacy project migration. Discovers modules, audits features,
  generates neutral specs, builds on any target stack, verifies parity.
  Supports large projects (15-50+ modules) via wave-based execution.
  Phases: discover -> plan waves -> audit -> extract shared -> spec -> build -> verify.
  Trigger: "migrate project", "discover modules", "audit module", "spec module",
  "build module", "verify module", "migration status", "migration progress",
  "plan waves", "wave status".
---

# Migration Toolkit Skill

Migrate any legacy project to any modern stack. Keeps existing database. Guarantees 90-100% feature parity through structured phases, wave-based execution, and automated tracking.

## Core Principle

**Files are memory. Each phase outputs files. The next phase only reads the previous phase's output — it does NOT re-read legacy code.**

```
Legacy code ──discover──→ MODULES-DISCOVERED.md
             ──waves────→ WAVE-PLAN.md
             ──capture──→ screenshots/ + flows/ + api-samples/
             ──audit────→ modules/{name}.md
             ──shared───→ shared/contracts.md + behaviors.md
             ──spec─────→ specs/{name}-spec.md  (stack-neutral)
             ──tests────→ Failing test suite    (TDD acceptance criteria)
             ──build────→ New code              (stack-specific, tests pass)
             ──verify───→ verify-log.md
```

## Prerequisites

- Legacy project accessible on local filesystem
- Target project(s) initialized (e.g., `laravel new`, `create-next-app`)
- Database accessible (for schema extraction)
- Python 3.9+ (for scripts)

## Recommended MCP Servers

| MCP Server | Purpose | Required? |
|---|---|---|
| **Playwright** | Capture legacy screenshots/flows (Phase 4), E2E testing (Phase 10) | Recommended |
| **Database** (`mcp-server-mysql` / `mcp-server-postgres`) | Direct DB queries for schema extraction and side-effect verification | Recommended |
| **Context7** | Look up target framework docs during build (Phase 9) | Optional |

## Workspace Structure

```
workspace/migration/
├── MIGRATION-PLAN.md              <- Master plan + high-level status
├── STACK-PROFILE.md               <- Source + target stack definition
├── WAVE-PLAN.md                   <- Wave assignments + gate criteria (large projects)
├── legacy/
│   ├── MODULES-DISCOVERED.md      <- Auto-discovered module boundaries
│   ├── DB-SCHEMA.md               <- Full database schema
│   ├── api-surface.md             <- All routes/endpoints
│   ├── INVENTORY.md               <- Complete feature inventory
│   └── modules/
│       ├── auth.md                <- Detailed audit per module
│       ├── users.md
│       └── ...
├── specs/
│   ├── auth-spec.md               <- Stack-neutral spec per module
│   ├── users-spec.md
│   └── ...
├── legacy/
│   ├── ...
│   ├── screenshots/               <- Legacy page screenshots (Phase 4, Playwright)
│   ├── flows/                     <- Recorded user flows + HAR files (Phase 4)
│   ├── api-samples/               <- Real API request/response pairs (Phase 4)
│   └── ui-patterns.md            <- Layout, forms, navigation patterns
├── progress/
│   ├── checklist.json             <- Feature-by-feature tracker (7 states per feature)
│   └── verify-log.md             <- Parity test results
└── shared/
    ├── types.md                   <- Shared data types, enums, constants
    ├── contracts.md               <- Cross-module interfaces (models, services, events, APIs)
    └── behaviors.md               <- Shared patterns (soft delete, audit log, approval workflow)
```

## Phases

### Phase 1: SETUP
Prompt: `prompts/01-setup.md`
1. User provides: source project path, target stack choice
2. Agent creates `migration/` directory structure
3. Agent fills `STACK-PROFILE.md` (from profile preset or custom)
4. Agent extracts DB schema -> `DB-SCHEMA.md`

### Phase 2: DISCOVER (1 isolated session)
Prompt: `prompts/02-discover.md`
- Scan source project using 3 signals: DB foreign keys, route prefixes, code imports
- Output: `MODULES-DISCOVERED.md` with boundaries, dependencies, complexity
- **REQUIRES human review + confirmation before proceeding**

### Phase 3: PLAN WAVES (for projects with 10+ modules)
Prompt: `prompts/03-plan-waves.md`
- Group modules into waves by dependency (topological sort)
- Wave 1 = foundation (no deps), Wave N = depends on all previous
- Define gate criteria per wave
- Output: `WAVE-PLAN.md`
- **REQUIRES human confirmation**

### Phase 4: CAPTURE LEGACY BEHAVIOR (optional, requires running legacy system)
Prompt: `prompts/04-capture-legacy.md`
- Uses Playwright MCP to screenshot every page and record user flows
- Captures real API responses as ground truth samples
- Documents UI patterns (layout, forms, navigation, error handling)
- Output: `legacy/screenshots/`, `legacy/flows/`, `legacy/api-samples/`, `legacy/ui-patterns.md`
- **Strongly recommended** — screenshots and HAR files are the most reliable reference

### Phase 5: AUDIT (1 isolated session PER module, parallelizable across ALL waves)
Prompt: `prompts/05-audit-module.md`
- Read source code for ONE module only
- Document: features, business rules, validation, side effects, edge cases
- Output: `legacy/modules/{name}.md`
- Update: `progress/checklist.json`
- **Can audit ALL modules in parallel regardless of wave order**

### Phase 6: EXTRACT SHARED (1 session per wave, after all modules in wave are audited)
Prompt: `prompts/06-extract-shared.md`
- Identify shared types, behaviors, and cross-module contracts from audit files
- Output: `shared/types.md`, `shared/behaviors.md`, `shared/contracts.md`
- Run once per wave before speccing that wave

### Phase 7: SPEC (1 isolated session PER module, parallelizable within wave)
Prompt: `prompts/07-spec-module.md`
- Read: `modules/{name}.md` + `DB-SCHEMA.md` + `shared/types.md`
- Do NOT read source code
- Write stack-neutral spec: endpoints, input/output, logic, rules
- Output: `specs/{name}-spec.md`

### Phase 8: GENERATE TESTS — TDD (1 isolated session PER module)
Prompt: `prompts/08-generate-tests.md`
- Read spec -> write failing tests BEFORE any implementation code
- API tests: happy path, auth, validation, not found, side effects per endpoint
- E2E tests: critical user flows via Playwright (if frontend in scope)
- Tests ARE the acceptance criteria — a feature is "done" when its tests pass
- Output: test files in target project, all failing (no implementation yet)

### Phase 9: BUILD (1 isolated session PER module, SEQUENTIAL by dependency within wave)
Prompt: `prompts/09-build-module.md`
- Read: `specs/{name}-spec.md` + `STACK-PROFILE.md` + `shared/contracts.md`
- Do NOT read source code or audit files
- Generate code in target project directory
- Run tests after each endpoint — feature done when test passes
- Update: `progress/checklist.json`

### Phase 10: VERIFY (1 session PER module)
Prompt: `prompts/10-verify-module.md`
- Run old + new side by side
- Call same endpoints, diff responses
- Log results to `progress/verify-log.md`
- Update: `progress/checklist.json`
- **Wave gate: all modules in wave must reach >=90% parity before next wave builds**

## Wave Execution for Large Projects (10+ modules)

```
           CAPTURE (Playwright, optional)    AUDIT (parallel, all waves)
           ┌──────────────────────┐         ┌───────────────────────────────┐
           │ Screenshot every     │         │ Audit all modules             │
           │ page, record flows,  │         │ simultaneously (read-only,    │
           │ capture API samples  │         │ no dependency constraints)    │
           └──────────┬───────────┘         └─────────────┬─────────────────┘
                      │                                   │
                      └──────────────┬────────────────────┘
                                     │
    ┌────────────────────────────────┼──────────────────────┐
    ▼                                ▼                      ▼
 Wave 1                           Wave 2                 Wave 3 ...
 Extract Shared                   (blocked)              (blocked)
    │
 Spec (parallel within wave)
    │
 Generate Tests (TDD — all tests fail)
    │
 Build (sequential — tests turn green)
    │
 Verify (API parity + E2E via Playwright)
    │
 Gate >=90%? ──yes──→ Unlock Wave 2
                      Extract Shared
                      Spec -> Tests -> Build -> Verify
                      Gate >=90%? -> Unlock Wave 3 ...
```

**Key optimization**: Audit is read-only and has no dependency constraints. Audit ALL modules upfront to maximize throughput. Only spec/build/verify follow wave order.

### Typical wave breakdown for ERP-scale projects

| Wave | Type | Examples | Module count |
|---|---|---|---|
| 1 | Foundation | Auth, Permissions, Settings, Company/Tenant | 3-5 |
| 2 | Master Data | Users, Contacts, Products, Warehouses, Chart of Accounts | 4-8 |
| 3 | Transactions | Sales Orders, Purchase Orders, Inventory, Manufacturing | 3-6 |
| 4 | Financial | Invoicing, Payments, Accounting, Payroll | 3-5 |
| 5 | Aggregation | Reports, Dashboard, Admin Panel, Audit Log | 3-5 |

### Shared contracts between waves

After each wave completes, `shared/contracts.md` is updated with:
- **Models** other modules can reference (e.g., User, Product)
- **Service methods** other modules can call
- **Events** other modules can listen to
- **API endpoints** other modules can consume

This replaces direct code reading — a module in Wave 3 reads the contract for Wave 1 modules instead of reading Wave 1 source code.

## Commands

```bash
# Phase 1: Extract DB schema
python3 scripts/discover_tables.py --db mysql://user:pass@host/dbname
python3 scripts/discover_tables.py --sql-dump /path/to/dump.sql

# Phase 2: Extract routes
python3 scripts/discover_routes.py --project ~/projects/legacy/

# Phase 10: Verify parity
python3 scripts/verify_parity.py --old http://localhost:8000 --new http://localhost:8001 --spec specs/auth-spec.md

# Progress report
python3 scripts/progress_report.py --format markdown
python3 scripts/progress_report.py --format telegram
```

## Stack Profiles Available

| Profile | Source | Target Backend | Target Frontend |
|---|---|---|---|
| `laravel-nextjs` | PHP (any) | Laravel 12 API | Next.js 15 |
| `django-react` | Any | Django 5 + DRF | React 19 + Vite |
| `fastapi-nuxt` | Any | FastAPI | Nuxt 4 |
| `spring-angular` | Any | Spring Boot 3 | Angular 19 |
| `custom` | Any | Any | Any |

## Key Rules

- **1 module = 1 isolated session** — prevents context overflow
- **Files are memory** — never hold legacy code in context across phases
- **Spec is stack-neutral** — describes WHAT, not HOW
- **Build order follows wave plan** — Wave N verified before Wave N+1 builds
- **Never guess** — if spec is incomplete, log to verify-log.md and ask human
- **No new migrations for existing tables** — map ORM models to existing schema
- **TDD: tests before code** — write failing tests from spec, then build until tests pass
- **Every endpoint must have at least 3 tests** — happy path, auth, validation
- **Human approves module boundaries and wave plan before work begins**
- **Wave gate** — each wave must reach >=90% parity before next wave proceeds
- **Audit all upfront** — audit is read-only and can happen for all modules in parallel
