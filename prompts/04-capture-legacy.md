# Phase 4: Capture Legacy Behavior

## Session type: ISOLATED
## Requires: Playwright MCP, legacy system running locally

## When to run
After Phase 2 (Discover) and before Phase 5 (Audit). The legacy system must be accessible at a local URL.

## Input
- `OLD_BASE_URL`: legacy system URL (e.g., http://localhost:8000)
- `migration/legacy/MODULES-DISCOVERED.md`: module list with routes
- `migration/legacy/api-surface.md`: all routes

## Purpose

Capture ground truth from the running legacy system. This is the definitive reference for what the new system must replicate. Documentation and code can lie — screenshots and recorded responses cannot.

## Tasks

### Step 1: Screenshot every page

For each route in `api-surface.md` that returns HTML (non-API routes):

1. Navigate to the page (authenticate first if needed)
2. Take a full-page screenshot
3. Save to `migration/legacy/screenshots/{module}/{page-name}.png`

**Organize by module:**
```
migration/legacy/screenshots/
├── auth/
│   ├── login.png
│   ├── register.png
│   └── forgot-password.png
├── products/
│   ├── product-list.png
│   ├── product-detail.png
│   └── product-create-form.png
├── orders/
│   ├── cart.png
│   ├── checkout-step1.png
│   ├── checkout-step2.png
│   └── order-history.png
└── admin/
    ├── dashboard.png
    └── user-management.png
```

### Step 2: Record critical user flows

For each module, identify 2-3 critical user flows and record them:

**Example flows to capture:**
- Login → Dashboard → View profile → Edit profile → Save
- Browse products → Add to cart → Checkout → Payment → Order confirmation
- Admin login → Create user → Assign role → Verify permissions

For each flow:
1. Start browser recording
2. Execute the flow step by step
3. Capture network requests (HAR file) at each step
4. Note: form fields, button labels, validation messages, redirect paths
5. Save to `migration/legacy/flows/{module}/{flow-name}/`

```
migration/legacy/flows/
├── auth/
│   └── login-flow/
│       ├── steps.md          <- Step-by-step description
│       ├── network.har       <- All HTTP requests/responses
│       └── screenshots/      <- Screenshot at each step
├── orders/
│   └── checkout-flow/
│       ├── steps.md
│       ├── network.har
│       └── screenshots/
```

### Step 3: Capture API responses (for API routes)

For each API endpoint:
1. Call with sample valid input
2. Record request + response (method, headers, body, status)
3. Save to `migration/legacy/api-samples/{module}/`

```json
{
  "endpoint": "POST /api/login",
  "request": {
    "headers": {"Content-Type": "application/json"},
    "body": {"email": "test@example.com", "password": "test123"}
  },
  "response": {
    "status": 200,
    "headers": {"Content-Type": "application/json"},
    "body": {"token": "...", "user": {"id": 1, "email": "..."}}
  }
}
```

### Step 4: Document UI patterns

Create `migration/legacy/ui-patterns.md`:
- Layout structure (sidebar? top nav? both?)
- Common components (data tables, forms, modals, notifications)
- Pagination style (numbered? infinite scroll? load more?)
- Form patterns (inline validation? submit validation? multi-step?)
- Error display (toast? inline? page-level?)
- Responsive behavior (mobile-friendly? desktop-only?)

## Output
1. `migration/legacy/screenshots/` — full-page screenshots per module
2. `migration/legacy/flows/` — recorded user flows with steps + HAR + screenshots
3. `migration/legacy/api-samples/` — sample API request/response pairs
4. `migration/legacy/ui-patterns.md` — common UI patterns

## RULES

- **Capture REAL behavior** — do not infer from code. Run the actual system.
- **Use realistic test data** — empty states look different from populated states
- **Capture error states too** — invalid login, validation errors, 404 pages
- **Do not modify the legacy system** — read-only observation
- **If a page requires specific state** (e.g., items in cart), set it up first then capture
- **HAR files may contain sensitive data** — mark them as private, do not commit to public repos
