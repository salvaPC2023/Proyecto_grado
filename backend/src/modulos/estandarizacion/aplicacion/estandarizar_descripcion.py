import logging
import re
import unicodedata

from src.modulos.ordenes_trabajo.dominio.modelos import MAX_DESCRIPCION_CIERRE

from ..dominio.codigos import reponer_codigos
from ..dominio.estructura import cumple_estructura
from ..dominio.mediciones import conserva_mediciones, quitar_unidades_agregadas
from ..dominio.modelos import MAX_ADVERTENCIAS, Advertencia, ContextoOT, Estandarizacion
from ..dominio.puertos import EstandarizacionRechazada, ServicioEstandarizacion

registro = logging.getLogger("uvicorn.error")


class DescripcionVacia(Exception):
    pass


class DescripcionAmbigua(Exception):
    """Muy pocas palabras para saber qué se hizo; no se llama al modelo"""


MIN_PALABRAS = 3


def numeros_de(texto: str) -> list[str]:
    # "1,5" y "1.5" cuentan como el mismo número
    return sorted(n.replace(",", ".") for n in re.findall(r"\d+(?:[.,]\d+)?", texto))


def estandarizar_descripcion(texto: str, servicio: ServicioEstandarizacion, contexto: ContextoOT | None = None) -> Estandarizacion:
    """Con el contexto de la OT, el modelo además revisa que la descripción sea coherente con la tarea
    y sus pasos; lo incoherente no se corrige: vuelve como advertencia para que el técnico lo revise"""
    texto = texto.strip()
    if not texto:
        raise DescripcionVacia()
    if len(re.findall(r"\w+", texto)) < MIN_PALABRAS:
        raise DescripcionAmbigua()

    respuesta = servicio.estandarizar(texto, contexto)
    resultado = corregir_respuesta(texto, respuesta.texto)
    # no se acepta un resultado vacío, fuera de la plantilla, que pierda o cambie algún valor numérico,
    # ni que quite o agregue una unidad; la app ofrece entonces continuar con el texto original
    motivo = motivo_de_rechazo(texto, resultado)
    if motivo:
        # queda en la terminal del backend para saber por qué falló (las pruebas con usuarios lo necesitan)
        registro.warning("Estandarización rechazada: %s", motivo)
        raise EstandarizacionRechazada(causa_de_rechazo(motivo), motivo)
    return Estandarizacion(texto=resultado, advertencias=advertencias_validas(texto, respuesta.advertencias))


def _normalizado(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return " ".join(re.sub(r"[^\w\s]", " ", sin_tildes.lower()).split())


def advertencias_validas(texto: str, advertencias: list[Advertencia]) -> list[str]:
    """Solo las advertencias cuya cita está en la descripción del técnico (sin importar mayúsculas, tildes
    ni puntuación), sin repetir y como máximo MAX_ADVERTENCIAS. Se muestran con la cita, para que el técnico
    vea qué parte de su texto revisar"""
    original = f" {_normalizado(texto)} "
    validas: list[str] = []
    for advertencia in advertencias:
        cita, motivo = _normalizado(advertencia.cita), advertencia.motivo.strip()
        if len(cita) < 3 or not motivo or f" {cita} " not in original:
            continue
        mensaje = f"{motivo} («{advertencia.cita.strip()}»)"
        if mensaje not in validas:
            validas.append(mensaje)
    return validas[:MAX_ADVERTENCIAS]


def corregir_respuesta(texto: str, resultado: str) -> str:
    """Lo que el sistema corrige antes de validar, porque el modelo lo hace mal aunque el prompt se lo prohíba:
    quita la unidad que el técnico no escribió y repone el código de equipo que el modelo quitó"""
    resultado = resultado.strip()
    if not resultado:
        return resultado
    return reponer_codigos(texto, quitar_unidades_agregadas(texto, resultado))


def causa_de_rechazo(motivo: str) -> str:
    """Agrupa el motivo técnico en la causa que se explica al técnico"""
    if motivo.startswith("la respuesta pasa"):
        return "larga"
    if motivo.startswith(("cambiaron los números", "se quitó o agregó")):
        return "datos"
    return "ambigua"  # vacía o fuera de la plantilla: el modelo no pudo ordenar la descripción


def motivo_de_rechazo(texto: str, resultado: str) -> str | None:
    """Por qué no se acepta la respuesta del modelo, o None si se acepta"""
    if not resultado:
        return "respuesta vacía"
    if len(resultado) > MAX_DESCRIPCION_CIERRE:
        return f"la respuesta pasa de {MAX_DESCRIPCION_CIERRE} caracteres"
    if not cumple_estructura(resultado):
        return "la respuesta no sigue la plantilla (Equipo intervenido, Actividades realizadas, Mediciones de ..., Materiales utilizados, Observaciones)"
    originales, nuevos = set(numeros_de(texto)), set(numeros_de(resultado))
    if originales != nuevos:
        return f"cambiaron los números: faltan {sorted(originales - nuevos)}, sobran {sorted(nuevos - originales)}"
    if not conserva_mediciones(texto, resultado):
        return "se quitó o agregó una unidad de medida"
    return None
