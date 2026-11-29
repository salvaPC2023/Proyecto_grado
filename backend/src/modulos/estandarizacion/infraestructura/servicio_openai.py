import json
import logging

import openai

from src.compartido.configuracion import settings

from ..dominio.modelos import Advertencia, ContextoOT, RespuestaModelo
from ..dominio.puertos import ServicioEstandarizacion, ServicioNoDisponible, TiempoAgotado
from .prompt_sistema import PROMPT_SISTEMA, mensaje_de_usuario

registro = logging.getLogger("uvicorn.error")


def leer_respuesta(contenido: str) -> RespuestaModelo:
    """El modelo responde un JSON con el texto y las advertencias; si no es un JSON válido, se rechaza"""
    try:
        datos = json.loads(contenido)
    except json.JSONDecodeError:
        registro.warning("Estandarización: la respuesta no es un JSON válido")
        raise ServicioNoDisponible()
    texto = datos.get("texto") if isinstance(datos, dict) else None
    advertencias = datos.get("advertencias") if isinstance(datos, dict) else None
    if not isinstance(texto, str):
        registro.warning("Estandarización: la respuesta no trae el campo texto")
        raise ServicioNoDisponible()
    if not isinstance(advertencias, list):
        advertencias = []
    return RespuestaModelo(texto=texto, advertencias=[
        Advertencia(cita=str(a.get("cita", "")), motivo=str(a.get("motivo", "")))
        for a in advertencias if isinstance(a, dict)
    ])


class ServicioEstandarizacionOpenAI(ServicioEstandarizacion):
    def estandarizar(self, texto: str, contexto: ContextoOT | None = None) -> RespuestaModelo:
        if not settings.openai_api_key:
            registro.warning("Estandarización no disponible: OPENAI_API_KEY está vacía en .env")
            raise ServicioNoDisponible()

        # sin reintentos, para que la espera nunca pase del tiempo límite
        cliente = openai.OpenAI(api_key=settings.openai_api_key, timeout=settings.openai_timeout_segundos, max_retries=0)
        try:
            respuesta = cliente.chat.completions.create(
                model=settings.openai_model,
                temperature=0.2,
                max_tokens=1024,
                # obliga al modelo a responder un JSON: el texto y las advertencias por separado
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": PROMPT_SISTEMA},
                    {"role": "user", "content": mensaje_de_usuario(texto, contexto)},
                ],
            )
        except openai.APITimeoutError:  # va antes porque también es un error de conexión
            registro.warning("Estandarización: OpenAI no respondió en %s s", settings.openai_timeout_segundos)
            raise TiempoAgotado()
        except openai.OpenAIError as error:  # clave inválida, sin saldo, límite de uso, sin conexión
            registro.warning("Estandarización: OpenAI rechazó la llamada (%s: %s)", type(error).__name__, error)
            raise ServicioNoDisponible()
        return leer_respuesta(respuesta.choices[0].message.content or "")
