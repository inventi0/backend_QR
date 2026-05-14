"""add product activation and claim fields

Revision ID: c1d2e3f4a5b6
Revises: 53047893116c
Create Date: 2026-05-14 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c1d2e3f4a5b6'
down_revision: Union[str, Sequence[str], None] = '53047893116c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # activation_code — уникальный код, вшитый в QR на физической футболке
    op.add_column('products', sa.Column('activation_code', sa.String(), nullable=True))
    op.create_unique_constraint('uq_products_activation_code', 'products', ['activation_code'])
    op.create_index('ix_products_activation_code', 'products', ['activation_code'])

    # claimed_by_user_id — пользователь, привязавший футболку к профилю
    op.add_column('products', sa.Column('claimed_by_user_id', sa.Integer(), nullable=True))
    op.create_foreign_key(
        'fk_products_claimed_by_user_id',
        'products', 'users',
        ['claimed_by_user_id'], ['id'],
        ondelete='SET NULL',
    )

    # claimed_at — дата привязки
    op.add_column('products', sa.Column('claimed_at', sa.DateTime(), nullable=True))


def downgrade() -> None:
    op.drop_column('products', 'claimed_at')
    op.drop_constraint('fk_products_claimed_by_user_id', 'products', type_='foreignkey')
    op.drop_column('products', 'claimed_by_user_id')
    op.drop_index('ix_products_activation_code', table_name='products')
    op.drop_constraint('uq_products_activation_code', 'products', type_='unique')
    op.drop_column('products', 'activation_code')
