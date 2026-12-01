"""Límite de tamaño para lo que entra. Cuenta lo recibido, así sirve aunque no se declare el tamaño."""
from fastapi import FastAPI
from starlette.exceptions import HTTPException

from .errores import respuesta

MAX_CUERPO = 1_500_000
MAX_AUDIOS = 40_000_000  # subir audios para clonar una voz
DEMASIADO = "Datos demasiado grandes."


def limite_para(metodo: str, ruta: str) -> int:
    return MAX_AUDIOS if metodo == "POST" and ruta == "/api/voces" else MAX_CUERPO


class LimiteCuerpo:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        limite = limite_para(scope["method"], scope["path"])
        largo = dict(scope["headers"]).get(b"content-length", b"0")
        if not largo.isdigit() or int(largo) > limite:
            return await respuesta(DEMASIADO, 413)(scope, receive, send)
        recibido = 0

        async def contar():
            nonlocal recibido
            mensaje = await receive()
            recibido += len(mensaje.get("body", b""))
            if recibido > limite:
                raise HTTPException(413, DEMASIADO)
            return mensaje
        await self.app(scope, contar, send)


def registrar_middleware(app: FastAPI) -> None:
    app.add_middleware(LimiteCuerpo)
