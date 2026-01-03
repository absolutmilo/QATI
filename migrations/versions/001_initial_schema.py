"""initial_schema

Revision ID: 001
Revises: 
Create Date: 2024-12-18 12:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy import text
import os

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    # Read BD0_1 from the project root
    # Adjust path: ../../BD0_1 relative to migrations/versions/
    file_path = os.path.join(os.path.dirname(__file__), '../../BD0_1')
    # Use psql subprocess for robust handling of PL/pgSQL and various escapes
    import subprocess
    
    try:
        # Read the file content
        with open(file_path, 'r', encoding='utf-8') as f:
            sql_content = f.read()
            
        # Execute using Alembic's connection
        # We split by special marker if needed, but usually op.execute(text()) handles blocks if the driver allows.
        # However, for safety with function definitions using $$, we pass the whole thing.
        # Note: sqlalchemy might not like mixed CREATE EXTENSION and other things if not in autocommit, 
        # but Alembic runs in a transaction usually.
        
        op.execute(text(sql_content))
        print("Successfully executed BD0_1 schema using SQLAlchemy.")
        
    except Exception as e:
        print(f"Error executing schema: {e}")
        raise

def downgrade() -> None:
    # Minimal downgrade - mainly for documentation since 
    # reverting a complex raw script is non-trivial without a dedicated revert script.
    op.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")
