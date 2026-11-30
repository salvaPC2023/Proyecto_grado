from abc import ABC, abstractmethod

from .modelos import ContextoOT, RespuestaModelo


class ServicioNoDisponible(Exception):
    """El proveedor falló, rechazó la clave o llegó a su límite de uso"""


class EstandarizacionRechazada(ServicioNoDisponible):
    """El modelo respondió, pero el sistema no acepta su texto. La causa dice al técnico qué revisar:
    "ambigua" (no se pudo ordenar en la plantilla), "datos" (perdió o cambió un número o una unidad)
    o "larga" (el resultado no cabe en el cierre)"""

    def __init__(self, causa: str, motivo: str = ""):
        super().__init__(motivo or causa)
        self.causa = causa


class TiempoAgotado(Exception):
    """El modelo no respondió dentro del tiempo límite"""


class ServicioEstandarizacion(ABC):
    @abstractmethod
    def estandarizar(self, texto: str, contexto: ContextoOT | None = None) -> RespuestaModelo:
        """Devuelve el texto estandarizado y las incoherencias que el modelo encontró con la OT;
        lanza ServicioNoDisponible o TiempoAgotado"""
        ...
