"""add_1b_and_aadhar_docs

Revision ID: f93ac7ab95f2
Revises: a4859790781f
Create Date: 2026-12-21 23:07:46.667260

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f93ac7ab95f2'
down_revision: Union[str, None] = 'a4859790781f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('farmer_verifications', sa.Column('land_1b_document_ref', sa.String(length=500), nullable=True))
    op.add_column('farmer_verifications', sa.Column('land_1b_document_mime', sa.String(length=100), nullable=True))
    op.create_index(op.f('ix_conversations_product_id'), 'conversations', ['product_id'], unique=False, if_not_exists=True)
    op.create_index(op.f('ix_farmer_verifications_reviewed_by'), 'farmer_verifications', ['reviewed_by'], unique=False, if_not_exists=True)
    op.create_index(op.f('ix_order_status_history_changed_by'), 'order_status_history', ['changed_by'], unique=False, if_not_exists=True)
    op.create_index(op.f('ix_reports_resolved_by'), 'reports', ['resolved_by'], unique=False, if_not_exists=True)
    op.create_index(op.f('ix_reviews_order_item_id'), 'reviews', ['order_item_id'], unique=False, if_not_exists=True)


def downgrade() -> None:
    op.drop_index(op.f('ix_reviews_order_item_id'), table_name='reviews')
    op.drop_index(op.f('ix_reports_resolved_by'), table_name='reports')
    op.drop_index(op.f('ix_order_status_history_changed_by'), table_name='order_status_history')
    op.drop_index(op.f('ix_farmer_verifications_reviewed_by'), table_name='farmer_verifications')
    op.drop_index(op.f('ix_conversations_product_id'), table_name='conversations')
    op.drop_column('farmer_verifications', 'land_1b_document_mime')
    op.drop_column('farmer_verifications', 'land_1b_document_ref')
