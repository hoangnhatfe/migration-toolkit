# Module Spec: {{MODULE_NAME}}

> Spec version: {{DATE}}
> Based on audit: `legacy/modules/{{MODULE_NAME}}.md`
> Status: {{draft|reviewed|approved}}

## Data Models

### {{ModelName}}
| Field | Type | Constraints | Notes |
|---|---|---|---|
| id | int, auto-increment | PK | |
| {{field}} | {{type}} | {{constraints}} | {{notes}} |

**Existing table**: `{{table_name}}` — DO NOT create migration for existing columns.

### {{ModelName2}}
...

## Relationships

```
User 1──N Order
Order 1──N OrderItem
OrderItem N──1 Product
```

## Endpoints

### {{METHOD}} {{/api/v1/path}}

**Auth**: {{required|optional|none}}
**Roles**: {{any|admin|owner}}

**Input**:
```json
{
  "field": "type — validation_rule"
}
```

**Validation**:
- `field`: required, type, min/max, unique, etc.

**Logic**:
1. {{step — describe business logic, not framework code}}
2. {{step}}
3. {{step}}

**Success response** ({{status_code}}):
```json
{
  "data": { },
  "message": "..."
}
```

**Error responses**:
| Code | Condition | Body |
|---|---|---|
| 401 | Not authenticated | `{"message": "Unauthenticated"}` |
| 403 | Not authorized | `{"message": "Forbidden"}` |
| 422 | Validation failed | `{"message": "...", "errors": {...}}` |

**Side effects**:
- {{Send email: template_name, to whom, when}}
- {{Create record in audit_logs}}
- {{Upload file to storage}}
- {{Fire event/notification}}

**Rate limiting**: {{e.g., 5 requests/minute per IP}}

---

### {{Next endpoint}}
...

## Background Jobs / Queues

- {{Job name}}: triggered when {{condition}}, does {{what}}

## Events / Notifications

- {{Event name}}: fired when {{condition}}, listeners: {{what happens}}

## Scheduled Tasks

- {{Task}}: runs {{schedule}}, does {{what}}

## File Uploads

- {{Field/feature}}: accepted types {{types}}, max size {{size}}, stored at {{path/disk}}

## Third-party Integrations

- {{Service name}}: used for {{purpose}}, API key required: {{env var name}}

## Frontend Pages (if applicable)

### {{Page: /path}}
- **Type**: {{list|detail|form|dashboard}}
- **Data source**: {{which API endpoint(s)}}
- **Interactive elements**: {{forms, modals, filters, pagination, search}}
- **Auth required**: {{yes/no}}

## Migration Notes

- {{Any special considerations for this module}}
- {{Legacy quirks that need to be preserved or intentionally changed}}
- {{Performance concerns with existing queries}}
