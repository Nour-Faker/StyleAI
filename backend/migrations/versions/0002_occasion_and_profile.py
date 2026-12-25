"""Occasion on recommendations, user profile, lookup indexes

Revision ID: 0002
Revises: 0001
"""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("outfit_recommendations", sa.Column("occasion", sa.String))
    op.create_index(
        "ix_outfit_recommendations_user_created",
        "outfit_recommendations",
        ["user_id", "created_at"],
    )
    op.create_index("ix_wardrobe_items_user_id", "wardrobe_items", ["user_id"])
    op.create_table(
        "user_profiles",
        sa.Column("user_id", sa.String, primary_key=True),
        sa.Column("city", sa.String, nullable=False),
        sa.Column("latitude", sa.Float, nullable=False),
        sa.Column("longitude", sa.Float, nullable=False),
    )


def downgrade():
    op.drop_table("user_profiles")
    op.drop_index("ix_wardrobe_items_user_id", "wardrobe_items")
    op.drop_index("ix_outfit_recommendations_user_created", "outfit_recommendations")
    with op.batch_alter_table("outfit_recommendations") as batch:
        batch.drop_column("occasion")
