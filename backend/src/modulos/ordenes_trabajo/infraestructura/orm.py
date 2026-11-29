import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, Enum as SQLEnum, ForeignKey, Numeric, SmallInteger, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.compartido.bd import Base

from src.modulos.acceso_roles.infraestructura import orm as _orm_acceso_roles
from src.modulos.ubicaciones_tecnicas.infraestructura import orm as _orm_ubicaciones


class OrdenDeTrabajoORM(Base):
    __tablename__ = "ordenes_de_trabajo"

    id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    titulo: Mapped[str] = mapped_column(String(150))
    tipo_de_orden: Mapped[str] = mapped_column(SQLEnum("OE01", "OE02", "OE03", "OE04", name="tipo_orden_enum", create_type=False))
    ubicacion_tecnica_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("ubicaciones_tecnicas.id"))
    creado_por_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("supervisores.id"))
    tecnico_asignado_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("tecnicos.id"))
    prioridad: Mapped[int] = mapped_column(SmallInteger)
    estatus: Mapped[str] = mapped_column(SQLEnum("asignada", "en_progreso", "cerrada", name="estatus_ot_enum", create_type=False))
    estatus_equipo: Mapped[bool] = mapped_column(Boolean)
    fecha_inic_planif: Mapped[datetime] = mapped_column(DateTime)
    fecha_fin_planif: Mapped[datetime] = mapped_column(DateTime)
    fecha_cierre: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    pasos: Mapped[list["PasoOTORM"]] = relationship(order_by="PasoOTORM.numero_paso", cascade="all, delete-orphan", lazy="selectin")
    apoyo: Mapped[list["ApoyoOTORM"]] = relationship(order_by="ApoyoOTORM.orden", cascade="all, delete-orphan", lazy="selectin")


class ApoyoOTORM(Base):
    """Técnicos de apoyo de la cuadrilla de una OT (el líder es tecnico_asignado_id)"""
    __tablename__ = "tecnicos_apoyo_ot"

    ot_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("ordenes_de_trabajo.id"), primary_key=True)
    tecnico_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("tecnicos.id"), primary_key=True)
    orden: Mapped[int] = mapped_column(SmallInteger)  # el orden en que el supervisor los eligió


class PasoOTORM(Base):
    __tablename__ = "pasos_de_ots"
    __table_args__ = (UniqueConstraint("ot_id", "numero_paso", name="uq_paso_numero"),)

    id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    ot_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("ordenes_de_trabajo.id"))
    numero_paso: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    descripcion: Mapped[str] = mapped_column(Text)
    clave_control: Mapped[str] = mapped_column(SQLEnum("PM01", "PMNN", name="clave_control_enum", create_type=False))
    horas_planificadas: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)

    cierre: Mapped["CierrePasoORM | None"] = relationship(uselist=False, lazy="selectin")


class CierrePasoORM(Base):
    __tablename__ = "cierres_paso_ot"
    # un solo cierre por paso: si un cierre se reenvía, la base rechaza el segundo (CierreDuplicado)
    __table_args__ = (UniqueConstraint("paso_ot_id", name="uq_cierre_paso"),)

    id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    paso_ot_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("pasos_de_ots.id"))
    fecha_hora_notificacion: Mapped[datetime] = mapped_column(DateTime)
    tiempo_real_trabajado: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    trabajo_finalizado: Mapped[bool] = mapped_column(Boolean)
    sin_trabajo_realizado: Mapped[bool] = mapped_column(Boolean)
    resultado_trabajo: Mapped[str] = mapped_column(String(12))
    descripcion_trabajo_realizado: Mapped[str] = mapped_column(Text)
