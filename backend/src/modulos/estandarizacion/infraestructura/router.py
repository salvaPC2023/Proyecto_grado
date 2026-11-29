from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from src.compartido.bd import get_db
from src.modulos.acceso_roles.infraestructura.dependencias import UsuarioAutenticado, requerir_tecnico
from src.modulos.acceso_roles.infraestructura.repositorio_tecnicos import RepositorioTecnicosSQL
from src.modulos.ordenes_trabajo.aplicacion.ver_detalle_ot import OTNoEncontrada, SinAccesoAOT, ver_detalle_ot
from src.modulos.ordenes_trabajo.infraestructura.repositorio_ordenes_trabajo import RepositorioOrdenesTrabajoSQL
from src.modulos.ubicaciones_tecnicas.infraestructura.repositorio_ubicaciones_tecnicas import RepositorioUbicacionesTecnicasSQL

from ..aplicacion.estandarizar_descripcion import DescripcionVacia, estandarizar_descripcion
from ..dominio.modelos import ContextoOT, PasoDeContexto
from ..dominio.puertos import ServicioNoDisponible, TiempoAgotado
from .servicio_openai import ServicioEstandarizacionOpenAI

router_descripciones = APIRouter(prefix="/descripciones", tags=["estandarizacion"])


class EstandarizarRequest(BaseModel):
    texto: str = Field(min_length=1, max_length=2000)
    # la OT y el paso que se cierran: con ellos el modelo revisa la coherencia de la descripción
    ot_id: UUID | None = None
    paso_id: UUID | None = None


class EstandarizarResponse(BaseModel):
    texto_estandarizado: str
    advertencias: list[str] = []  # incoherencias con la OT que el técnico debería revisar


def contexto_de(ot_id: UUID, paso_id: UUID | None, actual: UsuarioAutenticado, db: Session) -> ContextoOT:
    """El técnico solo puede pedir el contexto de una OT de su cuadrilla"""
    ot = ver_detalle_ot(ot_id, actual.id, actual.rol, RepositorioOrdenesTrabajoSQL(db), RepositorioTecnicosSQL(db))
    ubicacion = RepositorioUbicacionesTecnicasSQL(db).obtener_por_id(ot.ubicacion_tecnica_id)
    paso = next((p for p in ot.pasos if p.id == paso_id), None)
    return ContextoOT(
        titulo=ot.titulo,
        tipo_de_orden=ot.tipo_de_orden,
        ubicacion=" / ".join(n for n in (ubicacion.sector, ubicacion.subsector, ubicacion.sistema, ubicacion.subsistema) if n) if ubicacion else "",
        equipo_en_funcionamiento=ot.estatus_equipo,
        paso_actual=paso.descripcion if paso else "(no indicado)",
        # todos los pasos, también los PMNN: no se cierran, pero dicen cómo debe hacerse el trabajo
        pasos=[PasoDeContexto(p.clave_control, p.descripcion) for p in ot.pasos],
    )


@router_descripciones.post("/estandarizar", response_model=EstandarizarResponse)
def estandarizar_endpoint(datos: EstandarizarRequest, db: Session = Depends(get_db), actual: UsuarioAutenticado = Depends(requerir_tecnico)):
    try:
        contexto = contexto_de(datos.ot_id, datos.paso_id, actual, db) if datos.ot_id else None
    except OTNoEncontrada:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Orden de trabajo no encontrada")
    except SinAccesoAOT:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No tienes acceso a esta orden de trabajo")
    try:
        resultado = estandarizar_descripcion(datos.texto, ServicioEstandarizacionOpenAI(), contexto)
    except DescripcionVacia:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Escribe la descripción antes de estandarizarla")
    except TiempoAgotado:
        raise HTTPException(status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail="No se pudo estandarizar. Puedes continuar con tu texto original")
    except ServicioNoDisponible:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="No se pudo estandarizar. Puedes continuar con tu texto original")
    return EstandarizarResponse(texto_estandarizado=resultado.texto, advertencias=resultado.advertencias)
