"""cuadrilla de la OT

Pedido de la segunda institución: una OT la ejecuta una cuadrilla de uno o más técnicos. El líder sigue en
ordenes_de_trabajo.tecnico_asignado_id (es quien cierra los pasos); los demás quedan en tecnicos_apoyo_ot.
Las OT existentes quedan con una cuadrilla de un solo técnico, su líder.

Revision ID: 0007
Revises: 0006
Create Date: 2026-11-29

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0007"
down_revision: Union[str, Sequence[str], None] = "0006"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "tecnicos_apoyo_ot",
        sa.Column("ot_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("ordenes_de_trabajo.id"), primary_key=True),
        sa.Column("tecnico_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("tecnicos.id"), primary_key=True),
        sa.Column("orden", sa.SmallInteger(), nullable=False),
    )
    # para listar rápido las OT donde un técnico es apoyo
    op.create_index("ix_tecnicos_apoyo_ot_tecnico", "tecnicos_apoyo_ot", ["tecnico_id"])


def downgrade() -> None:
    op.drop_index("ix_tecnicos_apoyo_ot_tecnico", table_name="tecnicos_apoyo_ot")
    op.drop_table("tecnicos_apoyo_ot")
