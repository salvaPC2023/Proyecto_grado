from abc import ABC, abstractmethod

from .modelos import ContextoOT, RespuestaModelo


class ServicioNoDisponible(Exception):
    """El proveedor falló, rechazó la clave o llegó a su límite de uso"""


class TiempoAgotado(Exception):
    """El modelo no respondió dentro del tiempo límite"""


class ServicioEstandarizacion(ABC):
    @abstractmethod
    def estandarizar(self, texto: str, contexto: ContextoOT | None = None) -> RespuestaModelo:
        """Devuelve el texto estandarizado y las incoherencias que el modelo encontró con la OT;
        lanza ServicioNoDisponible o TiempoAgotado"""
        ...
