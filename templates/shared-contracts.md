# Shared Contracts

> Last updated: {{DATE}}

This file defines the interfaces between modules. When building Module A that depends on Module B, the agent reads this file instead of Module B's code.

## How to Use

- **During Audit (Phase 5)**: When auditing a module, document what it PROVIDES to other modules in the "Exports" section below.
- **During Build (Phase 9)**: When building a module that DEPENDS on another, read the relevant contract here instead of reading the other module's code or spec.

---

## Module: {{ModuleName}}

### Exports (what this module provides)

**Models available for relationships:**
| Model | Table | Key fields other modules reference |
|---|---|---|
| User | users | id, email, role |

**Service methods other modules can call:**
| Method | Input | Output | Description |
|---|---|---|---|
| AuthService.validateToken | token: string | User or null | Verify JWT and return user |

**Events emitted (other modules can listen):**
| Event | Payload | When |
|---|---|---|
| UserRegistered | {user_id, email} | After successful registration |

**API endpoints available for internal use:**
| Method | URL | Auth | Returns |
|---|---|---|---|
| GET | /api/v1/users/:id | Bearer | User resource |

### Imports (what this module needs from others)
- None (foundation module)

---

## Module: {{NextModuleName}}
(repeat pattern above)
