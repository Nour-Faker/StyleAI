"""Wardrobe items and outfit recommendations

Tables that already exist are left alone, so databases created before migrations
were set up can be upgraded without losing data.

Revision ID: 0001
Revises:
"""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    existing = sa.inspect(op.get_bind()).get_table_names()

    if "wardrobe_items" not in existing:
        op.create_table(
            "wardrobe_items",
            sa.Column("id", sa.String, primary_key=True),
            sa.Column("user_id", sa.String, nullable=False),
            sa.Column("category", sa.String),
            sa.Column("colors", sa.JSON),
            sa.Column("style_tags", sa.JSON),
            sa.Column("season", sa.JSON),
            sa.Column("formality_score", sa.Float),
            sa.Column("warmth_score", sa.Float),
            sa.Column("image_url", sa.String),
            sa.Column("brand", sa.String),
            sa.Column("notes", sa.Text),
            sa.Column("is_active", sa.Boolean),
            sa.Column("times_worn", sa.Integer),
            sa.Column("last_worn_at", sa.DateTime),
            sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
        )

    if "outfit_recommendations" not in existing:
        op.create_table(
            "outfit_recommendations",
            sa.Column("id", sa.String, primary_key=True),
            sa.Column("user_id", sa.String, nullable=False),
            sa.Column("item_ids", sa.JSON),
            sa.Column("confidence_score", sa.Float),
            sa.Column("context", sa.JSON),
            sa.Column("style_explanation", sa.String),
            sa.Column("feedback", sa.String),
            sa.Column("feedback_at", sa.DateTime),
            sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
        )


def downgrade():
    op.drop_table("outfit_recommendations")
    op.drop_table("wardrobe_items")
