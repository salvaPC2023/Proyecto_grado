import re

# Código de equipo: letras, guion opcional y números, como TE-01, TE01, TR-01 o B-12
_CODIGO = re.compile(r"\b([A-Za-z]{1,4})-?(\d{1,4})\b")
_EQUIPO = "Equipo intervenido:"


def _clave(letras: str, numero: str) -> str:
    """TE-01, TE01 y te01 son el mismo código"""
    return f"{letras.upper()}{numero}"


def codigos_de(texto: str) -> dict[str, str]:
    """Los códigos de equipo del texto, con la forma en que aparecen la primera vez"""
    codigos: dict[str, str] = {}
    for medicion in _CODIGO.finditer(texto):
        letras, numero = medicion.groups()
        # "45C" o "28db" son mediciones, no códigos: el código empieza con letras
        if letras.lower() in ("c", "db", "a", "v", "hz", "kw", "rpm", "bar", "psi", "mm", "kva", "kv"):
            continue
        codigos.setdefault(_clave(letras, numero), medicion.group(0))
    return codigos


def reponer_codigos(original: str, resultado: str) -> str:
    """El modelo a veces cambia "TE-05" por el nombre del equipo del contexto ("Ventilador de la torre"),
    aunque el prompt se lo prohíbe. Se repone aquí el código que el técnico escribió y el modelo quitó, al
    final de Equipo intervenido (o en esa línea, si el modelo no la puso), para que el texto no pierda ese dato"""
    faltan = [forma for clave, forma in codigos_de(original).items() if clave not in codigos_de(resultado)]
    if not faltan:
        return resultado
    lineas = resultado.splitlines()
    for i, linea in enumerate(lineas):
        if linea.strip().startswith(_EQUIPO):
            lineas[i] = f"{linea.rstrip()} {' '.join(faltan)}" if linea.strip() != _EQUIPO else f"{_EQUIPO} {' '.join(faltan)}"
            return "\n".join(lineas)
    return f"{_EQUIPO} {' '.join(faltan)}\n\n{resultado}"
