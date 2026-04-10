"""
Database Migration: Add Task Refinement Fields and Category Tables

This migration adds the following for the 001-spec-refinement feature:

1. ALTER TABLE tasks:
   - ADD COLUMN priority VARCHAR(10) DEFAULT 'none'
   - ADD COLUMN due_date TIMESTAMPTZ NULL
   - ADD COLUMN is_archived BOOLEAN DEFAULT FALSE
   - ADD INDEX idx_tasks_priority
   - ADD INDEX idx_tasks_due_date
   - ADD INDEX idx_tasks_is_archived

2. CREATE TABLE categories:
   - id UUID PRIMARY KEY
   - name VARCHAR(100) NOT NULL
   - user_id UUID NOT NULL (FK to users.id)
   - created_at TIMESTAMPTZ NOT NULL
   - INDEX idx_categories_user_id
   - INDEX idx_categories_user_name (unique constraint)

3. CREATE TABLE task_categories (junction table):
   - task_id UUID (FK to tasks.id, CASCADE DELETE)
   - category_id UUID (FK to categories.id, CASCADE DELETE)
   - Composite PRIMARY KEY (task_id, category_id)
   - INDEX idx_task_categories_category_id

4. Backfill:
   - All existing tasks: priority = 'none', due_date = NULL, is_archived = FALSE

Migration ID: 002-add-task-refinement
Created: 2026-04-11
[Task]: T006
[From]: spec-refinement/data-model.md §Migration Notes
"""

from sqlmodel import text
from db import engine
from typing import List


def migrate():
    """Run the migration."""

    with engine.connect() as conn:
        # 1. Add new columns to tasks table
        conn.execute(text("""
            ALTER TABLE tasks
            ADD COLUMN IF NOT EXISTS priority VARCHAR(10) DEFAULT 'none'
        """))

        conn.execute(text("""
            ALTER TABLE tasks
            ADD COLUMN IF NOT EXISTS due_date TIMESTAMPTZ NULL
        """))

        conn.execute(text("""
            ALTER TABLE tasks
            ADD COLUMN IF NOT EXISTS is_archived BOOLEAN DEFAULT FALSE
        """))

        # 2. Add new indexes to tasks table
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_tasks_priority
            ON tasks (priority)
        """))

        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_tasks_due_date
            ON tasks (due_date)
        """))

        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_tasks_is_archived
            ON tasks (is_archived)
        """))

        # 3. Create categories table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS categories (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                name VARCHAR(100) NOT NULL,
                user_id UUID NOT NULL REFERENCES users(id),
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
        """))

        # 4. Add indexes to categories
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_categories_user_id
            ON categories (user_id)
        """))

        conn.execute(text("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_categories_user_name
            ON categories (user_id, name)
        """))

        # 5. Create task_categories junction table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS task_categories (
                task_id UUID NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
                category_id UUID NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
                PRIMARY KEY (task_id, category_id)
            )
        """))

        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_task_categories_category_id
            ON task_categories (category_id)
        """))

        # 6. Backfill existing tasks
        conn.execute(text("""
            UPDATE tasks
            SET priority = 'none'
            WHERE priority IS NULL
        """))

        conn.execute(text("""
            UPDATE tasks
            SET due_date = NULL
            WHERE due_date IS NULL
        """))

        conn.execute(text("""
            UPDATE tasks
            SET is_archived = FALSE
            WHERE is_archived IS NULL
        """))

        conn.commit()


def rollback():
    """Rollback the migration."""

    with engine.connect() as conn:
        # Drop junction table
        conn.execute(text("DROP TABLE IF EXISTS task_categories"))

        # Drop categories table
        conn.execute(text("DROP TABLE IF EXISTS categories"))

        # Drop indexes from tasks
        conn.execute(text("DROP INDEX IF EXISTS idx_tasks_priority"))
        conn.execute(text("DROP INDEX IF EXISTS idx_tasks_due_date"))
        conn.execute(text("DROP INDEX IF EXISTS idx_tasks_is_archived"))

        # Drop columns from tasks
        conn.execute(text("ALTER TABLE tasks DROP COLUMN IF EXISTS priority"))
        conn.execute(text("ALTER TABLE tasks DROP COLUMN IF EXISTS due_date"))
        conn.execute(text("ALTER TABLE tasks DROP COLUMN IF EXISTS is_archived"))

        conn.commit()


if __name__ == "__main__":
    print("Running migration: 002-add-task-refinement")
    migrate()
    print("Migration completed successfully.")
