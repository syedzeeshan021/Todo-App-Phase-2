# ADR-005: Monorepo Structure with Separate Frontend and Backend Applications

## Status
Accepted

## Date
2026-02-14

## Context
The application requires both a frontend (Next.js) and backend (FastAPI) component that need to be developed and potentially deployed together. The architecture needs to balance the benefits of a unified codebase with the need for independent scaling and technology-specific optimizations. The solution must support the project's evolution across multiple phases while maintaining loose coupling between components.

## Decision
Implement a monorepo structure with physically separate frontend and backend applications in a single repository. The frontend will be in `phase2/frontend/` and backend in `phase2/backend/`. This approach provides the benefits of a unified repository while maintaining logical separation between the applications. This structure supports cross-phase evolution while keeping the applications independent.

## Alternatives Considered
- Separate repositories: Would provide complete independence but make cross-cutting changes more difficult and increase operational overhead
- Single integrated application: Would simplify deployment but couple frontend and backend technologies unnecessarily
- Micro-frontends architecture: Would add unnecessary complexity for this project scope
- Full microservices: Would be overkill for a single application with two main components

## Rationale
The monorepo approach balances the need for shared tooling, unified versioning, and simplified cross-cutting changes with the need for separate deployment and independent scaling. It allows for shared documentation and configuration while maintaining clear boundaries between frontend and backend concerns. This structure also supports the project's multi-phase evolution requirements as outlined in the constitution.

## Consequences
- Positive: Simplified dependency management, unified CI/CD pipeline, easier cross-cutting changes
- Negative: Larger repository size, potential for tighter coupling if boundaries aren't maintained
- Constraints: Both applications must coexist in the same repository; deployment processes need to handle both applications appropriately