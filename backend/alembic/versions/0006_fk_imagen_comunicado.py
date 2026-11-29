"""clave foránea de la imagen del comunicado

Las imágenes se guardan siempre en la tabla imagenes_comunicados (ya no en el disco del servidor), por lo que
la relación con comunicados puede protegerla PostgreSQL: comunicados.imagen debe ser el nombre de una imagen
existente. Antes de crear la restricción, un comunicado que apunte a una imagen que ya no existe (guardada en el
disco de un servidor que se reinició) se queda sin imagen.

Revision ID: 0006
Revises: 0005
Create Date: 2026-11-10

"""
from typing import Sequence, Union

from alembic import op

revision: str = "0006"
down_revision: Union[str, Sequence[str], None] = "0005"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        "UPDATE comunicados SET imagen = NULL "
        "WHERE imagen IS NOT NULL AND imagen NOT IN (SELECT nombre FROM imagenes_comunicados)"
    )
    op.create_foreign_key("fk_comunicados_imagen", "comunicados", "imagenes_comunicados", ["imagen"], ["nombre"])


def downgrade() -> None:
    op.drop_constraint("fk_comunicados_imagen", "comunicados", type_="foreignkey")
