import pytest

from src.modulos.estandarizacion.aplicacion.estandarizar_descripcion import DescripcionAmbigua, DescripcionVacia, estandarizar_descripcion
from src.modulos.estandarizacion.dominio.estructura import ACTIVIDADES, EQUIPO, MATERIALES, OBSERVACIONES, cumple_estructura, secciones_de
from src.modulos.estandarizacion.dominio.modelos import Advertencia, ContextoOT, PasoDeContexto, RespuestaModelo
from src.modulos.estandarizacion.dominio.puertos import EstandarizacionRechazada, ServicioEstandarizacion, ServicioNoDisponible
from src.modulos.estandarizacion.infraestructura.prompt_sistema import PROMPT_SISTEMA

# La respuesta de OpenAI no es determinista, así que no se prueba: se reemplaza por un servicio
# falso y se prueban las reglas que el sistema aplica a cualquier respuesta del modelo.


class ServicioFalso(ServicioEstandarizacion):
    """Reemplaza a OpenAI: devuelve siempre la respuesta indicada"""

    def __init__(self, respuesta: str, advertencias: list[Advertencia] | None = None):
        self.respuesta = respuesta
        self.advertencias = advertencias or []
        self.llamadas = 0
        self.contexto = None

    def estandarizar(self, texto, contexto=None):
        self.llamadas += 1
        self.contexto = contexto
        return RespuestaModelo(self.respuesta, self.advertencias)


ORIGINAL = "cambie el rodamiento del motor de la llenadora, temperatura 85 C, vibracion 4,5 mm/s"

RESPUESTA_CORRECTA = """Equipo intervenido: Motor de la llenadora

Actividades realizadas:
- Se cambió el rodamiento

Mediciones de temperatura:
- Motor: 85 °C

Mediciones de vibración:
- Motor: 4.5 mm/s"""


def test_respuesta_con_la_estructura_de_la_plantilla_se_acepta():
    resultado = estandarizar_descripcion(ORIGINAL, ServicioFalso(RESPUESTA_CORRECTA))

    assert resultado.texto == RESPUESTA_CORRECTA
    assert resultado.advertencias == []


def test_respuesta_sin_la_estructura_de_la_plantilla_se_rechaza():
    sin_estructura = "Se cambió el rodamiento del motor de la llenadora. Temperatura 85 °C y vibración 4.5 mm/s."

    with pytest.raises(EstandarizacionRechazada) as error:
        estandarizar_descripcion(ORIGINAL, ServicioFalso(sin_estructura))

    assert error.value.causa == "ambigua"


def test_respuesta_que_pierde_un_valor_numerico_se_rechaza():
    sin_la_vibracion = RESPUESTA_CORRECTA.replace("\n\nMediciones de vibración:\n- Motor: 4.5 mm/s", "")

    with pytest.raises(EstandarizacionRechazada) as error:
        estandarizar_descripcion(ORIGINAL, ServicioFalso(sin_la_vibracion))

    assert error.value.causa == "datos"


def test_respuesta_que_cambia_un_valor_numerico_se_rechaza():
    with pytest.raises(ServicioNoDisponible):
        estandarizar_descripcion(ORIGINAL, ServicioFalso(RESPUESTA_CORRECTA.replace("85", "58")))


def test_coma_y_punto_decimal_cuentan_como_el_mismo_numero():
    # el técnico escribió "4,5" y el modelo devolvió "4.5"
    assert estandarizar_descripcion(ORIGINAL, ServicioFalso(RESPUESTA_CORRECTA)).texto == RESPUESTA_CORRECTA


def test_si_el_modelo_agrega_una_unidad_que_el_tecnico_no_escribio_se_le_quita_y_se_acepta():
    original = "revision de la torre, agua entrada 35 y salida 29, estator 45 grados"
    respuesta = """Equipo intervenido: Torre

Mediciones de temperatura:
- Estator: 45 °C
- Agua entrada: 35 °C
- Agua salida: 29 °C"""

    resultado = estandarizar_descripcion(original, ServicioFalso(respuesta)).texto

    assert "- Agua entrada: 35\n- Agua salida: 29" in resultado
    assert "- Estator: 45 °C" in resultado  # la unidad que sí escribió se conserva


def test_respuesta_vacia_se_rechaza():
    with pytest.raises(ServicioNoDisponible):
        estandarizar_descripcion(ORIGINAL, ServicioFalso("   "))


def test_texto_vacio_no_llama_al_modelo():
    servicio = ServicioFalso(RESPUESTA_CORRECTA)

    with pytest.raises(DescripcionVacia):
        estandarizar_descripcion("   ", servicio)

    assert servicio.llamadas == 0


def test_una_descripcion_de_menos_de_3_palabras_es_ambigua_y_no_llama_al_modelo():
    servicio = ServicioFalso(RESPUESTA_CORRECTA)

    with pytest.raises(DescripcionAmbigua):
        estandarizar_descripcion("todo bien", servicio)

    assert servicio.llamadas == 0


# --- reglas de la estructura ---

def test_basta_una_seccion_porque_el_modelo_omite_las_vacias():
    assert cumple_estructura("Observaciones: No había repuesto")


def test_secciones_fuera_de_orden_no_cumplen():
    assert not cumple_estructura("Observaciones: Sin novedades\n\nEquipo intervenido: Motor")


def test_seccion_repetida_no_cumple():
    assert not cumple_estructura("Actividades realizadas:\n- Se limpió\n\nActividades realizadas:\n- Se ajustó")


def test_texto_antes_de_la_primera_seccion_no_cumple():
    assert not cumple_estructura("Claro, aquí tienes el texto:\n\nEquipo intervenido: Motor")


def test_una_seccion_que_no_es_de_la_plantilla_no_cumple():
    assert not cumple_estructura("Equipo intervenido: Motor\n\nResultados del trabajo:\n- Se cambió")


def test_las_secciones_de_mediciones_son_dinamicas_segun_la_magnitud():
    # pedido de la segunda institución (29/11/2026): antes solo existían termográficas y de vibración
    texto = (
        "Equipo intervenido: Transformador de 100 kVA\n\nActividades realizadas:\n- Se cambió el aceite\n\n"
        "Mediciones de temperatura:\n- Devanado: 65 °C\n\nMediciones eléctricas:\n- Aislamiento: 500\n\n"
        "Materiales utilizados:\n- Aceite dieléctrico: 500 litros\n\nObservaciones: Sin fugas"
    )

    assert cumple_estructura(texto)
    assert secciones_de(texto) == [EQUIPO, ACTIVIDADES, "Mediciones de temperatura:", "Mediciones eléctricas:", MATERIALES, OBSERVACIONES]


def test_una_seccion_vacia_no_cumple():
    # el resultado de la demostración: una sección de mediciones puesta para un dato que no lo era
    assert not cumple_estructura("Equipo intervenido: Motor\n\nMediciones de temperatura:\n\nObservaciones: Sin novedad")
    assert not cumple_estructura("Equipo intervenido:\n\nActividades realizadas:\n- Se limpió")


def test_una_misma_seccion_de_mediciones_no_se_repite():
    assert not cumple_estructura("Mediciones de presión:\n- Entrada: 3\n\nMediciones de presión:\n- Salida: 2")


def test_los_materiales_van_despues_de_las_mediciones_y_antes_de_observaciones():
    assert not cumple_estructura("Materiales utilizados:\n- Grasa: 1 kg\n\nMediciones de temperatura:\n- Motor: 40 °C")


def test_markdown_no_cumple():
    assert not cumple_estructura("**Equipo intervenido:** Motor")


def test_el_prompt_usa_los_mismos_titulos_que_la_validacion():
    # si alguien cambia un título en el prompt, la validación rechazaría todas las respuestas
    for titulo in (EQUIPO, ACTIVIDADES, "Mediciones de [magnitud]:", MATERIALES, OBSERVACIONES):
        assert titulo in PROMPT_SISTEMA
    assert "Mediciones termográficas" not in PROMPT_SISTEMA


# --- contexto de la OT y coherencia (segunda institución, 29/11/2026) ---

CONTEXTO = ContextoOT(
    titulo="Cambio de aceite del transformador", tipo_de_orden="OE01", ubicacion="Infraestructura / Edificios / Sistema Electrico",
    equipo_en_funcionamiento=False, paso_actual="Drenar y llenar con aceite dieléctrico",
    pasos=[PasoDeContexto("PMNN", "Desenergizar y bloquear el transformador"), PasoDeContexto("PM01", "Drenar y llenar con aceite dieléctrico")],
)


def test_el_contexto_de_la_ot_llega_al_modelo():
    servicio = ServicioFalso(RESPUESTA_CORRECTA)

    estandarizar_descripcion(ORIGINAL, servicio, CONTEXTO)

    assert servicio.contexto is CONTEXTO


def test_las_incoherencias_vuelven_como_advertencias_sin_cambiar_el_texto():
    original = "Se ha realizado el cambio de aceite en el transformador de 100 kva se ha utilizado para este trabajo 500 litros de agua"
    respuesta = ("Equipo intervenido: Transformador de 100 kVA\n\nActividades realizadas:\n- Se realizó el cambio de aceite\n\n"
                 "Materiales utilizados:\n- Agua: 500 litros")
    motivo = "El agua no corresponde a un cambio de aceite: revisa si fue aceite dieléctrico"
    advertencias = [Advertencia("500 litros de agua", motivo), Advertencia("", "Sin cita")]

    resultado = estandarizar_descripcion(original, ServicioFalso(respuesta, advertencias), CONTEXTO)

    assert resultado.texto == respuesta  # el dato del técnico no se corrige
    assert resultado.advertencias == [f"{motivo} («500 litros de agua»)"]  # la que no tiene cita se descarta


def test_una_advertencia_cuya_cita_no_escribio_el_tecnico_se_descarta():
    # evaluación de la versión 4.2: el modelo advertía "revisa si bloqueaste el ventilador" en casos coherentes,
    # por un paso PMNN que la descripción no mencionaba; esa advertencia no puede citar al técnico
    advertencias = [
        Advertencia("se bloqueó el ventilador", "Revisa si se bloqueó el ventilador"),
        Advertencia("Temperatura 85", "Revisa la temperatura"),  # sin importar mayúsculas
    ]

    resultado = estandarizar_descripcion(ORIGINAL, ServicioFalso(RESPUESTA_CORRECTA, advertencias))

    assert resultado.advertencias == ["Revisa la temperatura («Temperatura 85»)"]


def test_no_pasan_de_3_advertencias():
    citas = ["cambie el rodamiento", "del motor", "de la llenadora", "vibracion 4,5"]
    advertencias = [Advertencia(cita, f"Revisa {i}") for i, cita in enumerate(citas)]

    resultado = estandarizar_descripcion(ORIGINAL, ServicioFalso(RESPUESTA_CORRECTA, advertencias))

    assert [a.split(" («")[0] for a in resultado.advertencias] == ["Revisa 0", "Revisa 1", "Revisa 2"]


def test_el_mensaje_al_modelo_incluye_la_tarea_y_todos_los_pasos():
    from src.modulos.estandarizacion.infraestructura.prompt_sistema import mensaje_de_usuario

    mensaje = mensaje_de_usuario("cambie el aceite", CONTEXTO)

    assert "Título: Cambio de aceite del transformador" in mensaje
    assert "- [PMNN] Desenergizar y bloquear el transformador" in mensaje
    assert "Paso que se está cerrando: Drenar y llenar con aceite dieléctrico" in mensaje
    assert mensaje.endswith("Descripción del técnico:\ncambie el aceite")


@pytest.mark.parametrize("contenido", ["no es json", '{"advertencias": []}', "[1, 2]"])
def test_una_respuesta_que_no_es_el_json_esperado_se_rechaza(contenido):
    from src.modulos.estandarizacion.infraestructura.servicio_openai import leer_respuesta

    with pytest.raises(ServicioNoDisponible):
        leer_respuesta(contenido)


def test_lee_el_texto_y_las_advertencias_del_json():
    from src.modulos.estandarizacion.infraestructura.servicio_openai import leer_respuesta

    respuesta = leer_respuesta(
        '{"texto": "Observaciones: Sin novedad", "advertencias": [{"cita": "agua", "motivo": "Revisa el agua"}, "sin cita", 3]}'
    )

    assert respuesta.texto == "Observaciones: Sin novedad"
    assert respuesta.advertencias == [Advertencia("agua", "Revisa el agua")]


def test_una_respuesta_mas_larga_de_lo_que_se_puede_guardar_se_rechaza():
    larga = RESPUESTA_CORRECTA + "\n\nObservaciones:\n- " + "texto " * 800

    with pytest.raises(ServicioNoDisponible):
        estandarizar_descripcion(ORIGINAL, ServicioFalso(larga))
