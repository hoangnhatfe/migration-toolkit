# Phase 1: Setup Migration

## User Input
- `SOURCE_PATH`: path to the legacy project
- `TARGET_STACK`: stack profile name (laravel-nextjs, django-react, etc.) or custom
- `DB_CONNECTION`: connection string or database access method

## Tasks

### 1. Create workspace structure
```
workspace/migration/
├── MIGRATION-PLAN.md
├── STACK-PROFILE.md
├── legacy/
│   ├── modules/
│   └── (DB-SCHEMA.md, api-surface.md, INVENTORY.md will be created in Phase 2)
├── specs/
├── progress/
│   ├── checklist.json
│   └── verify-log.md
└── shared/
    └── types.md
```

### 2. Copy stack profile
- Read `skills/migration-toolkit/profiles/{{TARGET_STACK}}.md`
- Copy contents into `migration/STACK-PROFILE.md`
- If custom: user fills in the information

### 3. Extract DB schema
- Run: `python3 skills/migration-toolkit/scripts/discover_tables.py --db {{DB_CONNECTION}}`
- Or: Read migration files / SQL dump in the source project
- Output: `migration/legacy/DB-SCHEMA.md`

### 4. Create MIGRATION-PLAN.md
```markdown
# Migration Plan

- **Source**: {{SOURCE_PATH}}
- **Target stack**: {{TARGET_STACK}}
- **Database**: {{DB_TYPE}} — kept as-is, not migrated
- **Started**: {{DATE}}
- **Status**: Phase 1 — Setup complete

## Next step
Run Phase 2: Discovery
```

### 5. Init checklist.json
- Copy from `skills/migration-toolkit/templates/checklist-template.json`
- Fill in project info

## Output
- All files in `migration/` are ready
- Notify user: "Setup complete. Run Phase 2 — Discovery?"
