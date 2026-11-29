from datetime import date, datetime, time, timedelta
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.modulos.acceso_roles.infraestructura.orm import TecnicoORM

from ..dominio.modelos import PLAZO_DE_CIERRE, CierrePaso, EstatusOT, OrdenDeTrabajo, PasoOT, orden_de_paso
from ..dominio.puertos import CierreDuplicado, RepositorioOrdenesTrabajo
from .orm import ApoyoOTORM, CierrePasoORM, OrdenDeTrabajoORM, PasoOTORM


def rango_del_dia(fecha: date) -> tuple[datetime, datetime]:
    inicio = datetime.combine(fecha, time.min)
    return inicio, inicio + timedelta(days=1)


def cierre_a_dominio(orm: CierrePasoORM) -> CierrePaso:
    return CierrePaso(
        id=orm.id,
        paso_ot_id=orm.paso_ot_id,
        fecha_hora_notificacion=orm.fecha_hora_notificacion,
        tiempo_real_trabajado=orm.tiempo_real_trabajado,
        trabajo_finalizado=orm.trabajo_finalizado,
        sin_trabajo_realizado=orm.sin_trabajo_realizado,
        resultado_trabajo=orm.resultado_trabajo,
        descripcion_trabajo_realizado=orm.descripcion_trabajo_realizado,
    )


def paso_a_dominio(orm: PasoOTORM) -> PasoOT:
    return PasoOT(
        id=orm.id, ot_id=orm.ot_id, numero_paso=orm.numero_paso, descripcion=orm.descripcion, clave_control=orm.clave_control, horas_planificadas=orm.horas_planificadas,
        cierre=cierre_a_dominio(orm.cierre) if orm.cierre else None,
    )


def ot_a_dominio(orm: OrdenDeTrabajoORM) -> OrdenDeTrabajo:
    return OrdenDeTrabajo(
        id=orm.id,
        titulo=orm.titulo,
        tipo_de_orden=orm.tipo_de_orden,
        ubicacion_tecnica_id=orm.ubicacion_tecnica_id,
        tecnico_asignado_id=orm.tecnico_asignado_id,
        creado_por_id=orm.creado_por_id,
        prioridad=orm.prioridad,
        estatus_equipo=orm.estatus_equipo,
        estatus=orm.estatus,
        fecha_inic_planif=orm.fecha_inic_planif,
        fecha_fin_planif=orm.fecha_fin_planif,
        fecha_cierre=orm.fecha_cierre,
        pasos=sorted((paso_a_dominio(p) for p in orm.pasos), key=orden_de_paso),
        tecnicos_apoyo_ids=[a.tecnico_id for a in orm.apoyo],
    )


class RepositorioOrdenesTrabajoSQL(RepositorioOrdenesTrabajo):
    def __init__(self, sesion: Session):
        self._sesion = sesion

    def crear(self, ot: OrdenDeTrabajo) -> OrdenDeTrabajo:
        orm = OrdenDeTrabajoORM(
            id=ot.id,
            titulo=ot.titulo,
            tipo_de_orden=ot.tipo_de_orden,
            ubicacion_tecnica_id=ot.ubicacion_tecnica_id,
            creado_por_id=ot.creado_por_id,
            tecnico_asignado_id=ot.tecnico_asignado_id,
            prioridad=ot.prioridad,
            estatus=ot.estatus,
            estatus_equipo=ot.estatus_equipo,
            fecha_inic_planif=ot.fecha_inic_planif,
            fecha_fin_planif=ot.fecha_fin_planif,
            fecha_cierre=ot.fecha_cierre,
            pasos=[
                PasoOTORM(id=p.id, ot_id=p.ot_id, numero_paso=p.numero_paso, descripcion=p.descripcion, clave_control=p.clave_control, horas_planificadas=p.horas_planificadas)
                for p in ot.pasos
            ],
            apoyo=[ApoyoOTORM(ot_id=ot.id, tecnico_id=t, orden=i) for i, t in enumerate(ot.tecnicos_apoyo_ids, start=1)],
        )
        self._sesion.add(orm)
        self._sesion.commit()
        self._sesion.refresh(orm)
        return ot_a_dominio(orm)

    def obtener_por_id(self, id: UUID) -> OrdenDeTrabajo | None:
        orm = self._sesion.get(OrdenDeTrabajoORM, id)
        return ot_a_dominio(orm) if orm else None

    def registrar_cierre(self, ot_id: UUID, cierre: CierrePaso, estatus: EstatusOT, fecha_cierre: datetime | None) -> OrdenDeTrabajo:
        try:
            ot = self._sesion.get(OrdenDeTrabajoORM, ot_id)
            self._sesion.add(CierrePasoORM(
                id=cierre.id,
                paso_ot_id=cierre.paso_ot_id,
                fecha_hora_notificacion=cierre.fecha_hora_notificacion,
                tiempo_real_trabajado=cierre.tiempo_real_trabajado,
                trabajo_finalizado=cierre.trabajo_finalizado,
                sin_trabajo_realizado=cierre.sin_trabajo_realizado,
                resultado_trabajo=cierre.resultado_trabajo,
                descripcion_trabajo_realizado=cierre.descripcion_trabajo_realizado,
            ))
            ot.estatus = estatus
            ot.fecha_cierre = fecha_cierre
            self._sesion.commit()  # cierre y estado en una sola transacción
        except IntegrityError:
            self._sesion.rollback()
            raise CierreDuplicado()
        self._sesion.refresh(ot)
        return ot_a_dominio(ot)

    def listar_por_tecnico(self, tecnico_id: UUID, fecha: date | None = None) -> list[OrdenDeTrabajo]:
        # las OT donde es líder y también donde es apoyo de la cuadrilla
        es_apoyo = OrdenDeTrabajoORM.id.in_(select(ApoyoOTORM.ot_id).where(ApoyoOTORM.tecnico_id == tecnico_id))
        consulta = select(OrdenDeTrabajoORM).where(or_(OrdenDeTrabajoORM.tecnico_asignado_id == tecnico_id, es_apoyo))
        return self.ejecutar(consulta, fecha)

    def listar_por_grupo(self, grupo_id: UUID, fecha: date | None = None) -> list[OrdenDeTrabajo]:
        consulta = select(OrdenDeTrabajoORM).join(TecnicoORM, OrdenDeTrabajoORM.tecnico_asignado_id == TecnicoORM.id).where(TecnicoORM.grupo_id == grupo_id)
        return self.ejecutar(consulta, fecha)

    def listar_vencidas(self, hasta: datetime) -> list[OrdenDeTrabajo]:
        consulta = select(OrdenDeTrabajoORM).where(
            OrdenDeTrabajoORM.estatus != "cerrada", OrdenDeTrabajoORM.fecha_fin_planif <= hasta - PLAZO_DE_CIERRE,
        )
        return [ot_a_dominio(o) for o in self._sesion.scalars(consulta).all()]

    def ejecutar(self, consulta, fecha: date | None) -> list[OrdenDeTrabajo]:
        if fecha is not None:
            inicio_dia, fin_dia = rango_del_dia(fecha)
            consulta = consulta.where(OrdenDeTrabajoORM.fecha_inic_planif < fin_dia, OrdenDeTrabajoORM.fecha_fin_planif >= inicio_dia)
        consulta = consulta.order_by(OrdenDeTrabajoORM.fecha_inic_planif, OrdenDeTrabajoORM.prioridad, OrdenDeTrabajoORM.titulo, OrdenDeTrabajoORM.id)
        return [ot_a_dominio(o) for o in self._sesion.scalars(consulta).all()]
