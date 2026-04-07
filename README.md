# Migration Toolkit

Migrate any legacy project to any modern tech stack — automatically, module by module, with 90-100% feature parity guaranteed.

Works with AI agents (OpenClaw, Claude Code, or any LLM-based coding agent) that follow structured prompts. Designed to handle projects from small MVPs to 50+ module ERP systems without context overflow.

## The Problem

Migrating a legacy codebase is hard because:

- **Context limits** — AI agents can't read an entire legacy project at once
- **Feature loss** — easy to miss business rules buried in legacy code
- **No verification** — how do you know the new system actually behaves the same?
- **Cross-module dependencies** — large projects have deeply interconnected modules

## The Solution

**Files are memory.** Break migration into 10 phases. Each phase reads the previous phase's output file — never re-reads legacy code. Each module runs in an isolated session. Context never overflows.

```
Legacy code → Discover → Audit → Spec → Tests → Build → Verify
                (files)   (files)  (files)  (code)  (code)  (report)
```

## Quick Start

### 1. Choose your target stack

```bash
ls profiles/
# laravel-nextjs.md    — Laravel 12 + Next.js 15 (with TanStack Query, shadcn/ui, Scalar docs)
# django-react.md      — Django 5 + DRF + React 19
# fastapi-nuxt.md      — FastAPI + Nuxt 4
# spring-angular.md    — Spring Boot 3 + Angular 19
# custom.md            — Blank template for any stack
```

### 2. Tell your agent

```
Migrate the project at ~/projects/legacy-php/ to Laravel + Next.js.
Use the migration-toolkit skill.
```

The agent reads `SKILL.md`, follows the 10-phase pipeline, and creates all intermediate files automatically.

### 3. Or run manually, phase by phase

```bash
# Extract database schema
python3 scripts/discover_tables.py --db mysql://user:pass@localhost/mydb

# Extract routes from legacy project
python3 scripts/discover_routes.py --project ~/projects/legacy-php/

# ... agent handles Phases 2-9 via prompts ...

# Verify parity (old vs new)
python3 scripts/verify_parity.py \
  --old http://localhost:8000 \
  --new http://localhost:8001 \
  --spec migration/specs/auth-spec.md

# Check progress
python3 scripts/progress_report.py --format markdown
```

## Pipeline Overview

| Phase | Name | What happens | Session type |
|---|---|---|---|
| 1 | **Setup** | Init workspace, extract DB schema, copy stack profile | Single |
| 2 | **Discover** | Detect module boundaries from DB + routes + code structure | Isolated |
| 3 | **Plan Waves** | Group modules into dependency waves (for 10+ modules) | Single |
| 4 | **Capture Legacy** | Screenshot pages, record flows, capture API samples via Playwright | Isolated |
| 5 | **Audit** | Deep-read legacy code per module, document every feature | Isolated, parallel |
| 6 | **Extract Shared** | Identify shared types, behaviors, cross-module contracts | Per wave |
| 7 | **Spec** | Write stack-neutral spec from audit (endpoints, logic, validation) | Isolated, parallel |
| 8 | **Generate Tests** | TDD — write failing tests from spec before any code | Isolated |
| 9 | **Build** | Implement code to make tests pass, following stack profile | Isolated, sequential |
| 10 | **Verify** | Diff old vs new API responses, calculate parity score | Isolated |

### Context flow (how files prevent overflow)

```
Phase 2:  Read legacy code        → Write MODULES-DISCOVERED.md    → Forget legacy
Phase 5:  Read legacy module code → Write modules/auth.md          → Forget legacy
Phase 7:  Read modules/auth.md    → Write specs/auth-spec.md       → Forget audit
Phase 8:  Read specs/auth-spec.md → Write test files               → Forget spec
Phase 9:  Read specs/auth-spec.md → Write implementation code      → Tests pass
Phase 10: Read spec + call APIs   → Write verify-log.md            → Parity score
```

Each phase only reads the previous phase's output. The agent never needs the full legacy codebase in context.

## Wave Execution (Large Projects)

For projects with 10+ modules (e.g., ERP, CRM), modules are grouped into waves by dependency:

```
Wave 1 — Foundation     Auth, Permissions, Settings          (build first)
Wave 2 — Master Data    Users, Products, Contacts            (depends on Wave 1)
Wave 3 — Transactions   Orders, Inventory, Purchase          (depends on Wave 1+2)
Wave 4 — Financial      Invoicing, Payments, Accounting      (depends on Wave 1-3)
Wave 5 — Aggregation    Reports, Dashboard, Admin            (depends on all)
```

**Rules:**
- Audit ALL modules in parallel upfront (read-only, no dependency constraints)
- Spec/Build/Verify follow wave order — Wave N must reach >=90% parity before Wave N+1 builds
- Shared contracts file replaces direct code reading between waves

## File Structure

```
migration-toolkit/
├── SKILL.md                        # Agent manifest — full workflow documentation
├── README.md                       # This file
│
├── profiles/                       # Target stack definitions
│   ├── laravel-nextjs.md           #   Laravel 12 + Next.js 15
│   ├── django-react.md             #   Django 5 + React 19
│   ├── fastapi-nuxt.md             #   FastAPI + Nuxt 4
│   ├── spring-angular.md           #   Spring Boot 3 + Angular 19
│   └── custom.md                   #   Blank template
│
├── prompts/                        # Phase-specific agent instructions
│   ├── 01-setup.md
│   ├── 02-discover.md
│   ├── 03-plan-waves.md
│   ├── 04-capture-legacy.md
│   ├── 05-audit-module.md
│   ├── 06-extract-shared.md
│   ├── 07-spec-module.md
│   ├── 08-generate-tests.md
│   ├── 09-build-module.md
│   └── 10-verify-module.md
│
├── templates/                      # Output structure templates
│   ├── module-audit.md             #   Audit output format
│   ├── module-spec.md              #   Spec output format
│   ├── checklist-template.json     #   Progress tracker skeleton
│   ├── shared-contracts.md         #   Cross-module interface template
│   └── wave-plan.md                #   Wave assignment template
│
└── scripts/                        # Automation scripts (Python 3.9+)
    ├── discover_tables.py          #   DB schema → markdown (MySQL/Postgres/SQLite/SQL dump)
    ├── discover_routes.py          #   Route extraction (Laravel/raw PHP/Django/Express)
    ├── verify_parity.py            #   Automated old vs new API diff
    └── progress_report.py          #   Progress report (markdown/telegram)
```

## Workspace Created During Migration

When you start a migration, the following structure is created in your workspace:

```
workspace/migration/
├── MIGRATION-PLAN.md               # Master plan + status
├── STACK-PROFILE.md                 # Chosen stack (copied from profiles/)
├── WAVE-PLAN.md                     # Wave assignments (large projects)
│
├── legacy/                          # Everything learned from legacy
│   ├── DB-SCHEMA.md                 # Full database schema + relationships
│   ├── MODULES-DISCOVERED.md        # Detected module boundaries
│   ├── INVENTORY.md                 # Complete feature list
│   ├── api-surface.md              # All routes/endpoints
│   ├── ui-patterns.md              # Layout, forms, navigation patterns
│   ├── modules/                     # Per-module audit documents
│   ├── screenshots/                 # Legacy page screenshots (Playwright)
│   ├── flows/                       # Recorded user flows + HAR files
│   └── api-samples/                 # Real API request/response pairs
│
├── specs/                           # Stack-neutral specs (Phase 7 output)
│   ├── auth-spec.md
│   ├── users-spec.md
│   └── ...
│
├── shared/                          # Cross-module shared definitions
│   ├── types.md                     # Enums, value objects, constants
│   ├── contracts.md                 # Module interfaces (models, events, APIs)
│   └── behaviors.md                 # Shared patterns (soft delete, audit log)
│
└── progress/                        # Tracking
    ├── checklist.json               # Per-feature status across all phases
    └── verify-log.md                # API parity test results
```

## Recommended MCP Servers

| Server | Purpose | Phase |
|---|---|---|
| **Playwright** | Screenshot legacy pages, record flows, E2E testing | 4, 10 |
| **Database** (`mcp-server-mysql` / `mcp-server-postgres`) | Direct DB queries, schema extraction, side-effect verification | 1, 10 |
| **Context7** | Look up target framework documentation during build | 9 |

## Key Design Decisions

### Why files instead of memory?

AI agents have limited context windows. A 25-module ERP might have 500+ source files. By writing intermediate results to files, each phase only needs to read a small, focused document — typically 5-10 pages. Context never overflows regardless of project size.

### Why stack-neutral specs?

The spec (Phase 7) describes WHAT the system does, not HOW. This means:
- Switching from Laravel to Django = change the stack profile, re-run Phase 9. Specs stay the same.
- Backend and frontend teams can work from the same spec independently.
- Specs serve as permanent documentation after migration completes.

### Why TDD?

Tests written from the spec (Phase 8) serve as acceptance criteria. A feature is "done" when its test passes. This:
- Prevents regressions when building module 15 (modules 1-14 tests still pass)
- Removes ambiguity about completeness
- Lets the agent self-verify without human checking each endpoint

### Why waves?

Building all modules at once fails for interconnected systems. Wave-based execution ensures:
- Foundation modules (auth, permissions) are verified before dependent modules build
- Shared contracts between waves replace direct code coupling
- Each wave is a deliverable milestone — you can deploy incrementally

## Scripts Reference

### discover_tables.py

Extract database schema to structured markdown with relationship graphs and table clusters.

```bash
# From live database
python3 scripts/discover_tables.py --db mysql://user:pass@host:3306/dbname
python3 scripts/discover_tables.py --db postgresql://user:pass@host:5432/dbname
python3 scripts/discover_tables.py --db sqlite:///path/to/db.sqlite

# From SQL dump file
python3 scripts/discover_tables.py --sql-dump /path/to/dump.sql

# Custom output path
python3 scripts/discover_tables.py --db mysql://... --output /custom/path/schema.md
```

Output: `DB-SCHEMA.md` (markdown) + `DB-SCHEMA.json` (structured data)

### discover_routes.py

Extract routes/endpoints from legacy projects. Auto-detects framework.

```bash
# Auto-detect framework
python3 scripts/discover_routes.py --project ~/projects/legacy/

# Specify framework
python3 scripts/discover_routes.py --project ~/projects/legacy/ --framework laravel
# Supported: laravel, raw-php, django, express
```

Output: `api-surface.md` with routes grouped by prefix and module suggestions.

### verify_parity.py

Compare old and new system API responses automatically.

```bash
# From spec file (extracts endpoints automatically)
python3 scripts/verify_parity.py \
  --old http://localhost:8000 \
  --new http://localhost:8001 \
  --spec migration/specs/auth-spec.md

# From endpoint list
python3 scripts/verify_parity.py \
  --old http://localhost:8000 \
  --new http://localhost:8001 \
  --endpoints endpoints.json

# With authentication
python3 scripts/verify_parity.py \
  --old http://localhost:8000 \
  --new http://localhost:8001 \
  --spec migration/specs/auth-spec.md \
  --auth-old "Bearer old_token" \
  --auth-new "Bearer new_token"
```

Exit code: 0 if parity >= 90%, 1 otherwise.

### progress_report.py

Generate migration progress reports.

```bash
# Markdown report (full details)
python3 scripts/progress_report.py --format markdown

# Telegram-friendly compact report
python3 scripts/progress_report.py --format telegram
```

## Stack Profiles

Each profile defines source assumptions and target conventions including:
- Project structure and file organization
- ORM/model mapping strategy
- Auth implementation
- API response format
- Test framework and conventions
- Naming conventions
- Dependency list

| Profile | Backend | Frontend | Highlights |
|---|---|---|---|
| `laravel-nextjs` | Laravel 12, Sanctum, Scramble + Scalar | Next.js 15, TanStack Query, shadcn/ui | OpenAPI auto-generation, type-safe API client |
| `django-react` | Django 5, DRF, SimpleJWT | React 19, Vite, React Router v7 | `managed = False` for existing tables |
| `fastapi-nuxt` | FastAPI, SQLAlchemy 2.0 async, Pydantic v2 | Nuxt 4, Pinia, VeeValidate | Auto OpenAPI docs, async throughout |
| `spring-angular` | Spring Boot 3, JPA, Spring Security | Angular 19, standalone components | DTO pattern with MapStruct |
| `custom` | Any | Any | Blank template — fill in your own |

## License

Internal tool. Not published.
