"""
Database Migration: Add Performance Indexes to Tasks Table

This migration adds three indexes to the tasks table to meet SC-009
(<50ms query performance) as specified in the refinement specification.

Indexes Created:
1. ix_tasks_user_id - For user isolation queries (FR-005, FR-012)
2. ix_tasks_completed - For status filtering (US2 acceptance criteria)
3. ix_tasks_user_completed - Composite index for filtered user queries

Migration ID: 001-add-performance-indexes
Created: 2026-02-22
"""

from sqlmodel import SQLModel, Session, text
from db import engine
from typing import List


def create_indexes():
    """Create performance indexes on tasks table."""
    
    indexes = [
        # Index 1: user_id for user isolation queries
        """
        CREATE INDEX IF NOT EXISTS ix_tasks_user_id 
        ON tasks (user_id)
        """,
        
        # Index 2: completed for status filtering
        """
        CREATE INDEX IF NOT EXISTS ix_tasks_completed 
        ON tasks (completed)
        """,
        
        # Index 3: Composite index for filtered user queries
        """
        CREATE INDEX IF NOT EXISTS ix_tasks_user_completed 
        ON tasks (user_id, completed)
        """
    ]
    
    with engine.connect() as conn:
        for index_sql in indexes:
            print(f"Executing: {index_sql.strip()}")
            conn.execute(text(index_sql))
            print("✓ Index created successfully")
        
        conn.commit()
        print("\n✅ All indexes created successfully!")


def verify_indexes():
    """Verify that indexes were created correctly."""
    
    with engine.connect() as conn:
        # Query to list all indexes on tasks table
        result = conn.execute(text("""
            SELECT indexname, indexdef 
            FROM pg_indexes 
            WHERE tablename = 'tasks' 
            AND indexname LIKE 'ix_tasks%'
            ORDER BY indexname
        """))
        
        indexes = result.fetchall()
        
        print("\n📊 Indexes on tasks table:")
        print("-" * 60)
        
        required_indexes = {
            'ix_tasks_user_id': False,
            'ix_tasks_completed': False,
            'ix_tasks_user_completed': False
        }
        
        for indexname, indexdef in indexes:
            print(f"\n📌 {indexname}")
            print(f"   Definition: {indexdef}")
            
            if indexname in required_indexes:
                required_indexes[indexname] = True
        
        print("\n" + "=" * 60)
        print("Verification Results:")
        print("=" * 60)
        
        all_present = True
        for index_name, present in required_indexes.items():
            status = "✅ Present" if present else "❌ Missing"
            print(f"{index_name}: {status}")
            if not present:
                all_present = False
        
        if all_present:
            print("\n🎉 All required indexes are present!")
        else:
            print("\n⚠️  Some indexes are missing. Please review.")
        
        return all_present


def test_query_performance():
    """Test query performance with EXPLAIN ANALYZE."""
    
    print("\n🚀 Testing query performance with EXPLAIN ANALYZE:")
    print("=" * 60)
    
    test_queries = [
        (
            "User isolation query",
            "SELECT * FROM tasks WHERE user_id = '00000000-0000-0000-0000-000000000000'"
        ),
        (
            "Status filter query",
            "SELECT * FROM tasks WHERE completed = false"
        ),
        (
            "Composite filter query",
            "SELECT * FROM tasks WHERE user_id = '00000000-0000-0000-0000-000000000000' AND completed = false"
        )
    ]
    
    with engine.connect() as conn:
        for query_name, query_sql in test_queries:
            print(f"\n📝 {query_name}:")
            print(f"   SQL: {query_sql}")
            
            explain_result = conn.execute(text(f"EXPLAIN ANALYZE {query_sql}"))
            plan = explain_result.fetchall()
            
            print("   Execution Plan:")
            for row in plan:
                print(f"   {row[0]}")
            
            # Check if index scan is used
            plan_str = "\n".join([str(row[0]) for row in plan])
            if "Index Scan" in plan_str or "Index Only Scan" in plan_str:
                print("   ✅ Using index scan (GOOD)")
            elif "Seq Scan" in plan_str:
                print("   ⚠️  Using sequential scan (may need optimization)")
            else:
                print("   ℹ️  Scan type: Other")


def main():
    """Run the migration."""
    print("🔧 Starting database migration: Add Performance Indexes")
    print("=" * 60)
    
    # Step 1: Create indexes
    print("\n📌 Step 1: Creating indexes...")
    create_indexes()
    
    # Step 2: Verify indexes
    print("\n📌 Step 2: Verifying indexes...")
    verify_indexes()
    
    # Step 3: Test query performance
    print("\n📌 Step 3: Testing query performance...")
    test_query_performance()
    
    print("\n" + "=" * 60)
    print("✅ Migration completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
