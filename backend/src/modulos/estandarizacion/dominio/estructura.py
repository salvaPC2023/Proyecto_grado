import re

# Secciones de la plantilla de salida, en su orden. El prompt de sistema usa los mismos títulos
# (un test comprueba que coincidan); cada sección es opcional porque el modelo omite las vacías.
# Las secciones de mediciones son dinámicas (pedido de la segunda institución, 29/11/2026): el modelo
# nombra la magnitud medida ("Mediciones de temperatura:", "Mediciones de presión:", "Mediciones eléctricas:")
# en vez de usar siempre "Mediciones termográficas". Van después de Actividades y antes de Observaciones.
EQUIPO = "Equipo intervenido:"
ACTIVIDADES = "Actividades realizadas:"
MATERIALES = "Materiales utilizados:"
OBSERVACIONES = "Observaciones:"
SECCIONES = (EQUIPO, ACTIVIDADES, "Mediciones de ...:", MATERIALES, OBSERVACIONES)

_MEDICIONES = re.compile(r"^Mediciones [^:]{3,40}:$")
_MARCAS_MARKDOWN = ("**", "```", "#")


def _seccion_de(linea: str) -> tuple[int, str] | None:
    """Posición de la sección con la que empieza la línea y su título, o None si no es un título"""
    if linea.startswith(EQUIPO):
        return 0, EQUIPO
    if linea.startswith(ACTIVIDADES):
        return 1, ACTIVIDADES
    if _MEDICIONES.match(linea):
        return 2, linea  # pueden ser varias, una por magnitud, en cualquier orden entre ellas
    if linea.startswith(MATERIALES):
        return 3, MATERIALES
    if linea.startswith(OBSERVACIONES):
        return 4, OBSERVACIONES
    return None


def secciones_de(texto: str) -> list[str]:
    """Títulos de las secciones del texto, en el orden en que aparecen"""
    return [s[1] for s in (_seccion_de(l.strip()) for l in texto.splitlines()) if s is not None]


def cumple_estructura(texto: str) -> bool:
    """True si el texto sigue la plantilla: al menos una sección, en orden, sin repetir, sin secciones
    vacías, sin texto antes de la primera y en texto plano"""
    lineas = [linea.strip() for linea in texto.splitlines() if linea.strip()]
    if not lineas or any(linea.startswith(_MARCAS_MARKDOWN) or "**" in linea for linea in lineas):
        return False
    # nada antes de la primera sección: descarta respuestas como "Claro, aquí tienes:"
    if _seccion_de(lineas[0]) is None:
        return False

    anterior, vistos, con_contenido = -1, set(), True
    for linea in lineas:
        seccion = _seccion_de(linea)
        if seccion is None:
            # un título que no es de la plantilla no se acepta como contenido de la sección anterior
            if not linea.startswith("-") and linea.endswith(":"):
                return False
            con_contenido = True
            continue  # contenido de la sección en curso, por ejemplo "- Se cambió el rodamiento"
        if not con_contenido:  # la sección anterior quedó vacía
            return False
        posicion, titulo = seccion
        if posicion < anterior or titulo in vistos or (posicion == anterior and posicion != 2):
            return False  # fuera de orden o repetida
        anterior = posicion
        vistos.add(titulo)
        # "Equipo intervenido: Motor" y "Observaciones: ..." llevan el contenido en la misma línea
        con_contenido = bool(linea[len(titulo):].strip()) if titulo in (EQUIPO, OBSERVACIONES) else False
    return con_contenido
