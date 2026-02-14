# ADR-006: Deployment Strategy - Frontend on Vercel, Backend Self-Hosted

## Status
Accepted

## Date
2026-02-14

## Context
The application needs to be deployed to production with a strategy that leverages the strengths of each technology stack while maintaining security and performance requirements. The frontend and backend have different deployment requirements and scaling characteristics. The solution must support the project's performance goals and security requirements while being cost-effective.

## Decision
Deploy the frontend application to Vercel (leveraging Next.js static generation and edge capabilities) and self-host the backend API on a dedicated server. This approach leverages Vercel's optimized Next.js hosting while maintaining control over the backend infrastructure and data. The backend will be deployed to a cloud provider or self-hosted environment with proper security configurations.

## Alternatives Considered
- Backend on Vercel Functions: Would limit database connection management and potentially increase cold start times
- Backend on AWS/GCP: Would add complexity for this initial phase without clear benefits
- Full self-hosting: Would increase operational overhead but provide more control
- Backend as a Service (Supabase, Firebase): Would limit customization and potentially increase costs as usage grows

## Rationale
Vercel provides excellent optimization for Next.js applications with features like automatic image optimization, CDN distribution, and edge caching. Self-hosting the backend provides full control over the API, database connections, and security configuration. This split deployment model maintains the loose coupling between frontend and backend while leveraging platform-specific optimizations.

## Consequences
- Positive: Optimized frontend performance on Vercel; full backend control for security and data management
- Negative: More complex deployment pipeline; need to manage CORS between domains; separate monitoring required
- Constraints: Backend API must be accessible from Vercel domain; separate deployment pipelines to manage; cross-domain security considerations