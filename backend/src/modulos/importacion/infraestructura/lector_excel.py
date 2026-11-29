from io import BytesIO
from zipfile import BadZipFile

from openpyxl import load_workbook

from ..dominio.modelos import FilaGrupo, FilaOT, FilaPersonal, FilaUbicacion
from ..dominio.puertos import PlantillaInvalida
from ..dominio.reglas import normalizar

# encabezados de cada tabla de la plantilla de SAP, en orden de izquierda a derecha
ENCABEZADOS_PERSONAL = ["nombre completo", "grupo planificador", "supervisor"]
ENCABEZADOS_UBICACIONES = ["sector", "subsector", "sistema", "subsistema"]
# opcional: nombre y turno del grupo de cada supervisor; empieza en "grupo" para no confundirse con la columna Supervisor de Personal
ENCABEZADOS_GRUPOS = ["grupo", "turno", "supervisor"]
# opcional, solo para el supervisor: una fila por paso de cada OT. Técnico Líder y Técnicos de Apoyo forman
# la cuadrilla; los apoyos van en una sola celda separados por coma
ENCABEZADOS_OTS = [
    "ot", "titulo", "tipo", "ubicacion tecnica", "tecnico lider", "tecnicos de apoyo", "prioridad", "inicio", "fin",
    "equipo en funcionamiento", "clave", "descripcion del paso", "horas",
]
# el formato anterior a la cuadrilla (una sola columna Técnico) se sigue aceptando
ENCABEZADOS_OTS_SIN_CUADRILLA = [
    "ot", "titulo", "tipo", "ubicacion tecnica", "tecnico", "prioridad", "inicio", "fin",
    "equipo en funcionamiento", "clave", "descripcion del paso", "horas",
]
_CAMPOS_OT = {
    "ot": "ot", "titulo": "titulo", "tipo": "tipo", "ubicacion tecnica": "ubicacion", "tecnico lider": "tecnico",
    "tecnico": "tecnico", "tecnicos de apoyo": "tecnicos_apoyo", "prioridad": "prioridad", "inicio": "inicio", "fin": "fin",
    "equipo en funcionamiento": "equipo_en_funcionamiento", "clave": "clave", "descripcion del paso": "descripcion_paso", "horas": "horas",
}


def _texto(valor) -> str:
    return "" if valor is None else str(valor).strip()


def _leer_tabla(libro, encabezados: list[str], *alternativos: list[str]) -> list[tuple[int, list[str]]]:
    """Busca la fila de encabezados en cualquier hoja y devuelve las filas de abajo hasta la primera vacía.
    Si la tabla tiene uno de los encabezados alternativos, cada fila viene en el orden de esos encabezados"""
    for hoja in libro.worksheets:
        for fila in hoja.iter_rows():
            for celda in fila:
                if normalizar(_texto(celda.value)) != encabezados[0]:
                    continue
                columna = celda.column
                vecinos = lambda cantidad: [normalizar(_texto(hoja.cell(celda.row, columna + i).value)) for i in range(cantidad)]
                usados = next((e for e in (encabezados, *alternativos) if vecinos(len(e)) == e), None)
                if usados is None:
                    raise PlantillaInvalida(
                        f"Los encabezados de la tabla en la hoja {hoja.title}, fila {celda.row}, deben ser: "
                        + ", ".join(e.title() for e in encabezados)
                    )
                datos = []
                numero = celda.row + 1
                while True:
                    valores = [_texto(hoja.cell(numero, columna + i).value) for i in range(len(usados))]
                    if not any(valores):
                        return datos
                    datos.append((numero, valores))
                    numero += 1
    return []


def _abrir(contenido: bytes):
    try:
        return load_workbook(BytesIO(contenido), read_only=False, data_only=True)
    except (BadZipFile, KeyError, ValueError, OSError):
        raise PlantillaInvalida("El archivo no es un Excel válido (.xlsx)")


def leer_ots(contenido: bytes) -> list[FilaOT]:
    filas = []
    for numero, valores in _leer_tabla(_abrir(contenido), ENCABEZADOS_OTS, ENCABEZADOS_OTS_SIN_CUADRILLA):
        encabezados = ENCABEZADOS_OTS if len(valores) == len(ENCABEZADOS_OTS) else ENCABEZADOS_OTS_SIN_CUADRILLA
        filas.append(FilaOT(fila=numero, **{_CAMPOS_OT[e]: v for e, v in zip(encabezados, valores)}))
    return filas


def leer_plantilla(contenido: bytes) -> tuple[list[FilaPersonal], list[FilaUbicacion], list[FilaGrupo]]:
    libro = _abrir(contenido)
    personal = [FilaPersonal(numero, *valores) for numero, valores in _leer_tabla(libro, ENCABEZADOS_PERSONAL)]
    ubicaciones = [FilaUbicacion(numero, *valores) for numero, valores in _leer_tabla(libro, ENCABEZADOS_UBICACIONES)]
    grupos = [FilaGrupo(numero, *valores) for numero, valores in _leer_tabla(libro, ENCABEZADOS_GRUPOS)]
    return personal, ubicaciones, grupos
