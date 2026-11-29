from datetime import datetime, time
from decimal import Decimal
from uuid import uuid4

import pytest

from src.modulos.ordenes_trabajo.aplicacion.crear_ot import CuadrillaInvalida, DemasiadasOTs, DescripcionDePasoInvalida, FechasInvalidas, HorasInvalidas, PasoSolicitado, PrioridadInvalida, SinPasoPM01, SupervisorNoEncontrado, TecnicoFueraDeGrupo, UbicacionNoEncontrada, crear_ot
from src.modulos.acceso_roles.dominio.modelos import Supervisor
from src.modulos.ordenes_trabajo.dominio.modelos import PASOS_SEGURIDAD, PasoOT, orden_de_paso
from src.modulos.ubicaciones_tecnicas.dominio.modelos import UbicacionTecnica
from tests.modulos.ordenes_trabajo.repositorios_falsos import RepositorioOrdenesTrabajoFalso, RepositorioSupervisoresFalso, RepositorioTecnicosFalso, RepositorioUbicacionesFalso


SUPERVISOR = uuid4()
OTRO_SUPERVISOR = uuid4()
REGISTRO_SUPERVISOR = Supervisor(id=uuid4(), usuario_id=SUPERVISOR, horario_entrada=time(7), horario_salida=time(15))
TECNICO = uuid4()
APOYO_1, APOYO_2 = uuid4(), uuid4()
TECNICO_DE_OTRO_GRUPO = uuid4()
UBICACION = UbicacionTecnica(id=uuid4(), sector="Embotellado", subsector="Area 1", sistema="Llenadora")


@pytest.fixture
def repositorios():
    return {
        "repositorio_ots": RepositorioOrdenesTrabajoFalso(),
        "repositorio_ubicaciones": RepositorioUbicacionesFalso([UBICACION]),
        "repositorio_tecnicos": RepositorioTecnicosFalso(supervisor_de_tecnico={TECNICO: SUPERVISOR, APOYO_1: SUPERVISOR, APOYO_2: SUPERVISOR, TECNICO_DE_OTRO_GRUPO: OTRO_SUPERVISOR}),
        "repositorio_supervisores": RepositorioSupervisoresFalso([REGISTRO_SUPERVISOR]),
    }


def pm01(horas="2.5", descripcion="Cambiar rodamiento"):
    return PasoSolicitado(descripcion=descripcion, clave_control="PM01", horas_planificadas=Decimal(horas) if horas is not None else None)


def pmnn(descripcion="Revisar guardas", horas=None):
    return PasoSolicitado(descripcion=descripcion, clave_control="PMNN", horas_planificadas=Decimal(horas) if horas is not None else None)


def _crear(repositorios, **cambios):
    datos = dict(
        titulo="Sobrecalentamiento de transformador",
        tipo_de_orden="OE01",
        ubicacion_tecnica_id=UBICACION.id,
        tecnico_asignado_id=TECNICO,
        prioridad=1,
        estatus_equipo=False,
        fecha_inic_planif=datetime(2026, 10, 10, 8, 0),
        fecha_fin_planif=datetime(2026, 10, 10, 12, 0),
        pasos=[pm01()],
        supervisor_usuario_id=SUPERVISOR,
    )
    datos.update(cambios)
    return crear_ot(**datos, **repositorios)


def test_crea_la_ot_asignada_y_la_guarda(repositorios):
    ot = _crear(repositorios)

    assert ot.estatus == "asignada"
    assert ot.creado_por_id == REGISTRO_SUPERVISOR.id
    assert ot.creado_por_id != SUPERVISOR
    assert repositorios["repositorio_ots"].obtener_por_id(ot.id) is ot


def test_los_3_primeros_pasos_son_los_de_seguridad(repositorios):
    ot = _crear(repositorios)

    assert tuple(p.descripcion for p in ot.pasos[:3]) == PASOS_SEGURIDAD
    assert all(p.clave_control == "PMNN" and p.horas_planificadas is None for p in ot.pasos[:3])


def test_los_pasos_de_seguridad_no_llevan_numero_y_los_del_supervisor_empiezan_en_1(repositorios):
    # prueba con usuarios del 23/10/2026: antes el primer paso del supervisor era el 4
    ot = _crear(repositorios, pasos=[pmnn(), pm01()])

    assert [p.numero_paso for p in ot.pasos] == [None, None, None, 1, 2]
    assert [p.clave_control for p in ot.pasos[3:]] == ["PMNN", "PM01"]
    assert all(p.ot_id == ot.id for p in ot.pasos)


@pytest.mark.parametrize("prioridad", [0, 5])
def test_prioridad_fuera_de_1_a_4_lanza_error(repositorios, prioridad):
    with pytest.raises(PrioridadInvalida):
        _crear(repositorios, prioridad=prioridad)


def test_fecha_fin_anterior_a_la_de_inicio_lanza_error(repositorios):
    with pytest.raises(FechasInvalidas):
        _crear(repositorios, fecha_inic_planif=datetime(2026, 10, 10, 12, 0), fecha_fin_planif=datetime(2026, 10, 10, 8, 0))


def test_se_permite_una_fecha_de_inicio_en_el_pasado(repositorios):
    ot = _crear(repositorios, fecha_inic_planif=datetime(2020, 1, 1, 8, 0), fecha_fin_planif=datetime(2020, 1, 1, 12, 0))

    assert ot.fecha_inic_planif.year == 2020


def test_sin_paso_pm01_lanza_error(repositorios):
    with pytest.raises(SinPasoPM01):
        _crear(repositorios, pasos=[pmnn()])


@pytest.mark.parametrize("horas", [None, "0"])
def test_pm01_sin_horas_o_con_cero_lanza_error(repositorios, horas):
    with pytest.raises(HorasInvalidas):
        _crear(repositorios, pasos=[pm01(horas=horas)])


def test_pmnn_con_horas_lanza_error(repositorios):
    with pytest.raises(HorasInvalidas):
        _crear(repositorios, pasos=[pm01(), pmnn(horas="1")])


def test_ubicacion_inexistente_lanza_error(repositorios):
    with pytest.raises(UbicacionNoEncontrada):
        _crear(repositorios, ubicacion_tecnica_id=uuid4())


def test_tecnico_de_otro_grupo_lanza_error(repositorios):
    with pytest.raises(TecnicoFueraDeGrupo):
        _crear(repositorios, tecnico_asignado_id=TECNICO_DE_OTRO_GRUPO)


def test_si_una_regla_falla_no_se_guarda_nada(repositorios):
    with pytest.raises(TecnicoFueraDeGrupo):
        _crear(repositorios, tecnico_asignado_id=TECNICO_DE_OTRO_GRUPO)

    assert repositorios["repositorio_ots"].ots == {}


def test_usuario_que_no_es_supervisor_no_puede_crear(repositorios):
    with pytest.raises(SupervisorNoEncontrado):
        _crear(repositorios, supervisor_usuario_id=uuid4())

    assert repositorios["repositorio_ots"].ots == {}


def test_al_leer_la_ot_los_pasos_de_seguridad_van_primero_en_su_orden():
    # en la base no llevan número, así que el orden se arma con PASOS_SEGURIDAD
    ot_id = uuid4()
    paso = lambda numero, texto: PasoOT(id=uuid4(), ot_id=ot_id, numero_paso=numero, descripcion=texto, clave_control="PMNN")
    desordenados = [paso(2, "Montar"), paso(None, PASOS_SEGURIDAD[2]), paso(1, "Desmontar"), paso(None, PASOS_SEGURIDAD[0]), paso(None, PASOS_SEGURIDAD[1])]

    ordenados = sorted(desordenados, key=orden_de_paso)

    assert [p.descripcion for p in ordenados] == [*PASOS_SEGURIDAD, "Desmontar", "Montar"]


def test_un_pm01_no_se_planifica_con_mas_de_12_horas(repositorios):
    with pytest.raises(HorasInvalidas):
        _crear(repositorios, pasos=[pm01(horas="12.5")])
    assert _crear(repositorios, pasos=[pm01(horas="12")]).pasos[-1].horas_planificadas == Decimal("12")


def test_la_descripcion_de_un_paso_no_pasa_de_500_caracteres(repositorios):
    with pytest.raises(DescripcionDePasoInvalida):
        _crear(repositorios, pasos=[pm01(descripcion="a" * 501)])


def test_un_tecnico_no_recibe_mas_de_5_ot_el_mismo_dia(repositorios):
    # pedido de la segunda institución (29/11/2026): antes eran 10
    for _ in range(5):
        _crear(repositorios)

    with pytest.raises(DemasiadasOTs, match="líder ya tiene 5 órdenes de trabajo el 10/10/2026"):
        _crear(repositorios)


def test_el_limite_cuenta_las_ot_donde_el_tecnico_es_apoyo(repositorios):
    for _ in range(5):
        _crear(repositorios, tecnicos_apoyo_ids=[APOYO_1])

    with pytest.raises(DemasiadasOTs, match="técnico de apoyo"):
        _crear(repositorios, tecnico_asignado_id=APOYO_2, tecnicos_apoyo_ids=[APOYO_1])
    with pytest.raises(DemasiadasOTs, match="líder"):
        _crear(repositorios, tecnico_asignado_id=APOYO_1)


def test_crea_la_ot_con_su_cuadrilla(repositorios):
    ot = _crear(repositorios, tecnicos_apoyo_ids=[APOYO_1, APOYO_2])

    assert ot.tecnico_asignado_id == TECNICO
    assert ot.tecnicos_apoyo_ids == [APOYO_1, APOYO_2]
    assert ot.cuadrilla == [TECNICO, APOYO_1, APOYO_2]


def test_la_cuadrilla_puede_ser_de_un_solo_tecnico(repositorios):
    ot = _crear(repositorios)

    assert ot.cuadrilla == [TECNICO]


def test_un_tecnico_de_apoyo_de_otro_grupo_no_se_acepta(repositorios):
    with pytest.raises(TecnicoFueraDeGrupo):
        _crear(repositorios, tecnicos_apoyo_ids=[APOYO_1, TECNICO_DE_OTRO_GRUPO])


@pytest.mark.parametrize("apoyo", [[TECNICO], [APOYO_1, APOYO_1]])
def test_el_lider_o_un_apoyo_no_se_repite_en_la_cuadrilla(repositorios, apoyo):
    with pytest.raises(CuadrillaInvalida):
        _crear(repositorios, tecnicos_apoyo_ids=apoyo)


def test_el_limite_es_por_dia(repositorios):
    for _ in range(5):
        _crear(repositorios)

    otro_dia = _crear(repositorios, fecha_inic_planif=datetime(2026, 10, 11, 8), fecha_fin_planif=datetime(2026, 10, 11, 12))

    assert otro_dia.fecha_inic_planif.day == 11
