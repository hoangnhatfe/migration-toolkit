# Phase 2: Discover Modules

## Session type: ISOLATED
## Context budget: Can be large — this is the only time the entire project structure is read

## Input
- `SOURCE_PATH`: {{path to legacy project}}
- `migration/legacy/DB-SCHEMA.md`: already exists from Phase 1

## Tasks

Scan the entire source project to detect module boundaries. Do NOT read detailed logic — only read structure.

### Step 1: Database signal
Read `DB-SCHEMA.md`. Draw a dependency graph:
- Which tables have foreign keys to each other?
- Cluster tables with direct FK relationships into groups
- Orphan tables (no FK) = may be a separate module or lookup table

### Step 2: Route signal
Scan route definition files in the source project:
- PHP: `routes/web.php`, `routes/api.php`, or look for patterns like `Route::` / `$app->get` / `$router->`
- If old framework: look for `.htaccess` rewrite rules, front controller
- If no-framework: scan all files containing `$_GET`, `$_POST`, header redirect
- Group routes by URL prefix level 1-2: `/users/*`, `/products/*`, `/admin/*`
- Output: `migration/legacy/api-surface.md`

### Step 3: Code structure signal
- List all controllers / handlers / views
- For each controller: list the methods (public functions)
- Look at naming patterns: `UserController`, `ProductService`, etc.
- Do not read method bodies — only names + signatures

### Step 4: Merge signals into module boundaries

For each discovered module, record:

```markdown
## Module: {{Name}}
- **Tables**: [list]
- **Routes**: [list or prefix pattern]
- **Controllers**: [list]
- **Models/Classes**: [list]
- **Complexity**: low (<5 routes, <3 tables) | medium (5-15 routes) | high (>15 routes or complex logic)
- **Dependencies**: [modules that this module MUST have before it]
- **Notes**: [anything notable — shared models, god controllers, dead code signals]
```

### Step 5: Dependency order
Sort modules by dependency:
1. Foundation modules (Auth, shared/core) — build first
2. Independent modules (Products, Categories) — build in parallel
3. Dependent modules (Orders depends on Products + Auth) — build later
4. Aggregate modules (Admin, Dashboard, Reports) — build last

### Step 6: Output

1. `migration/legacy/MODULES-DISCOVERED.md` — full analysis
2. `migration/legacy/api-surface.md` — all routes
3. Update `migration/MIGRATION-PLAN.md` — add module list + dependency order

## IMPORTANT

- Output file MUST have a "## Needs Human Review" section at the end
- List decisions you are NOT confident about
- Example: "Controller XyzController has 30 methods — should it be split into 2 modules or kept as 1?"
- **Do NOT proceed to Phase 3 until the user confirms module boundaries**

## Handling edge cases

### God Controller (1 file with too many methods)
-> Split by route prefix or by the model that the methods operate on

### No clear structure (raw PHP files)
-> Each PHP file may be 1 "page" = 1 feature
-> Group pages by topic: all pages related to users = User module

### Microservices / multiple entry points
-> Each service = 1 natural module

### Dead code / unused routes
-> Mark as "possibly dead" — user confirms before skipping
