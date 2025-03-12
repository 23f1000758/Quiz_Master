"""change chapter field to quiz in question

Revision ID: b83597061730
Revises: 6dd8a938075c
Create Date: 2025-03-12 02:07:06.686819
"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "b83597061730"
down_revision = "6dd8a938075c"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("question", schema=None) as batch_op:
        batch_op.add_column(sa.Column("quiz_id", sa.Integer(), nullable=False))
        # Just create new FK (don't try to drop the old one explicitly)
        batch_op.create_foreign_key(
            "question_quiz_id_fkey", "quiz", ["quiz_id"], ["id"]
        )
        # Just drop the old column; SQLite drops its constraint with it
        batch_op.drop_column("chapter_id")


def downgrade():
    with op.batch_alter_table("question", schema=None) as batch_op:
        batch_op.add_column(sa.Column("chapter_id", sa.Integer(), nullable=False))
        batch_op.create_foreign_key(
            "question_chapter_id_fkey", "chapter", ["chapter_id"], ["id"]
        )
        batch_op.drop_column("quiz_id")
