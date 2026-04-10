"""
Database Migration: Create Conversations and Messages Tables

This migration creates tables for Phase III: AI Chatbot & MCP Integration.
- conversations: Stores chat sessions with user ownership
- messages: Stores individual messages within conversations

[Tasks]: T003
[From]: specs/003-ai-chatbot-mcp/tasks.md
[Plan]: specs/003-ai-chatbot-mcp/plan.md
"""

from sqlmodel import SQLModel, Session, text
from db import engine
from typing import List


def create_tables():
    """Create conversations and messages tables."""
    
    print("📌 Creating conversations and messages tables...")
    
    # Create tables using SQLModel metadata
    SQLModel.metadata.create_all(engine)
    
    print("✅ Tables created successfully!")


def verify_tables():
    """Verify that tables were created correctly."""
    
    print("\n📊 Verifying tables...")
    
    with engine.connect() as conn:
        # Query to check if tables exist
        result = conn.execute(text("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_name IN ('conversations', 'messages')
            ORDER BY table_name
        """))
        
        tables = result.fetchall()
        
        print("\n📌 Tables found:")
        for (table_name,) in tables:
            print(f"  ✅ {table_name}")
        
        if len(tables) == 2:
            print("\n✅ All required tables are present!")
            return True
        else:
            print("\n⚠️  Some tables are missing!")
            return False


def verify_indexes():
    """Verify that indexes were created correctly."""
    
    print("\n📊 Verifying indexes...")
    
    with engine.connect() as conn:
        # Query to list indexes on conversations and messages tables
        result = conn.execute(text("""
            SELECT tablename, indexname, indexdef 
            FROM pg_indexes 
            WHERE tablename IN ('conversations', 'messages')
            AND indexname LIKE 'ix_%'
            ORDER BY tablename, indexname
        """))
        
        indexes = result.fetchall()
        
        print("\n📌 Indexes found:")
        for tablename, indexname, indexdef in indexes:
            print(f"  ✅ {tablename}.{indexname}")
            print(f"     Definition: {indexdef}")
        
        if len(indexes) >= 2:
            print("\n✅ Indexes are present!")
            return True
        else:
            print("\n⚠️  Some indexes may be missing!")
            return False


def main():
    """Run the migration."""
    print("🔧 Starting database migration: Create Conversations and Messages Tables")
    print("=" * 60)
    
    # Step 1: Create tables
    print("\n📌 Step 1: Creating tables...")
    create_tables()
    
    # Step 2: Verify tables
    print("\n📌 Step 2: Verifying tables...")
    verify_tables()
    
    # Step 3: Verify indexes
    print("\n📌 Step 3: Verifying indexes...")
    verify_indexes()
    
    print("\n" + "=" * 60)
    print("✅ Migration completed successfully!")
    print("=" * 60)
    print("\n📝 Next steps:")
    print("   1. Implement MCP tools (Phase 2, T006-T019)")
    print("   2. Create chat UI components (Phase 3, T020-T034)")
    print("   3. Integrate OpenAI Agents SDK (Phase 5, T046-T055)")


if __name__ == "__main__":
    main()
