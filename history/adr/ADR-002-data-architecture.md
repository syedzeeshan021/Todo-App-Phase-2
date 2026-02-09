# ADR-002: Data Architecture and ORM Strategy

## Status
Accepted

## Date
2026-02-08

## Context
The application requires a robust data layer that supports user isolation, efficient querying, and follows security best practices. The solution must work with Neon Serverless PostgreSQL and integrate well with the FastAPI backend. Performance considerations include preventing N+1 queries and ensuring efficient filtering for user-specific data access.

## Decision
Use SQLModel as the ORM/ODM layer, combining SQLAlchemy's power with Pydantic's validation and type hints. Implement user isolation at the query level by always filtering by user_id, and create appropriate indexes on user_id and completed fields for efficient filtering.

## Alternatives Considered
- Pure SQLAlchemy: More control but lacks Pydantic integration and requires more boilerplate code
- Tortoise ORM: Async-first but less mature than SQLModel and doesn't integrate as well with Pydantic
- Prisma: Different ecosystem (Node.js focused) and doesn't align with our Python backend stack
- Raw SQL queries: Maximum control but loses ORM benefits and increases security risks

## Rationale
SQLModel provides the best combination of features for our FastAPI application, offering both SQLAlchemy's flexibility and Pydantic's validation. The tight integration with FastAPI's request/response models reduces code duplication. The approach of implementing user isolation at the query level ensures data security while maintaining performance through proper indexing.

## Consequences
- Positive: Strong type safety, automatic validation, clean integration with FastAPI, efficient querying with proper indexes
- Negative: Learning curve for SQLModel, potential complexity in advanced queries
- Constraints: All data access must go through the ORM layer; queries must always consider user isolation