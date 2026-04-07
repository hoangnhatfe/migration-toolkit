# Module Audit: {{MODULE_NAME}}

> Audited: {{DATE}}
> Source files scanned: {{FILE_COUNT}}
> Complexity: {{low|medium|high}}

## Tables Used

| Table | Columns (key ones) | Relationships |
|---|---|---|
| {{table}} | {{columns}} | {{FK/relations}} |

## Routes / Endpoints

| Method | URL | Auth? | Description |
|---|---|---|---|
| {{method}} | {{url}} | {{yes/no}} | {{what it does}} |

## Features

### {{Feature 1 Name}}
- **What**: {{user-facing behavior}}
- **Input**: {{what data comes in}}
- **Logic**:
  1. {{step 1}}
  2. {{step 2}}
  3. {{step 3}}
- **Output**: {{what user sees / API returns}}
- **Validation rules**: {{list rules}}
- **Side effects**: {{emails sent, files created, logs written, notifications, etc.}}
- **Edge cases**: {{what happens when X fails, empty input, duplicates, etc.}}

### {{Feature 2 Name}}
...

## Business Rules (cross-feature)

- {{Rule 1: e.g., "Users can only see their own orders"}}
- {{Rule 2: e.g., "Admin can override price but must leave audit log"}}
- ...

## Middleware / Guards

- {{middleware name}}: {{what it does, which routes use it}}

## Shared Dependencies

- **Models from other modules**: {{list models imported from elsewhere}}
- **Services/helpers used**: {{shared utilities this module calls}}
- **This module provides to others**: {{what other modules depend on from here}}

## Files Scanned

```
{{list of all source files read during this audit}}
```

## Open Questions

- {{Anything unclear, ambiguous logic, dead code, possible bugs in legacy}}
