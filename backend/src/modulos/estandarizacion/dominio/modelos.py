from dataclasses import dataclass, field


@dataclass
class PasoDeContexto:
    clave_control: str  # PM01 se cierra; PMNN no se cierra, pero informa cómo se hace el trabajo
    descripcion: str


@dataclass
class ContextoOT:
    """Lo que el modelo necesita saber de la OT para revisar si la descripción del técnico es coherente.
    Pedido de la segunda institución (29/11/2026): antes el modelo solo recibía el texto del técnico"""
    titulo: str
    tipo_de_orden: str
    ubicacion: str
    equipo_en_funcionamiento: bool
    paso_actual: str
    pasos: list[PasoDeContexto] = field(default_factory=list)


@dataclass
class Advertencia:
    """Una incoherencia con la OT. La cita son las palabras exactas del técnico que la muestran: si no
    aparecen en su descripción, el sistema descarta la advertencia (el modelo no puede advertir por algo
    que el técnico no escribió, como un paso que no mencionó)"""
    cita: str
    motivo: str  # frase corta para el técnico, por ejemplo: el agua no corresponde a un cambio de aceite


@dataclass
class RespuestaModelo:
    texto: str
    advertencias: list[Advertencia] = field(default_factory=list)


@dataclass
class Estandarizacion:
    """Lo que vuelve a la app: el texto ya validado y las advertencias que pasaron el control de la cita"""
    texto: str
    advertencias: list[str] = field(default_factory=list)


MAX_ADVERTENCIAS = 3
