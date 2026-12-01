"""Voces con IA gratis: Chatterbox Multilingual, un modelo abierto que corre en Hugging Face.
No guarda voces: clona en cada frase a partir de una muestra, que se queda en nuestra base."""
import os
import secrets
import tempfile
import threading

from gradio_client import Client, handle_file

from app.dominio.entidades import ArchivoAudio
from app.dominio.errores import IaNoDisponible

from .repositorios.muestras import MuestrasPostgres

PREFIJO = "chatterbox-"
EXTENSIONES = {"audio/mpeg": ".mp3", "audio/mp4": ".m4a", "audio/x-m4a": ".m4a", "audio/aac": ".aac",
               "audio/ogg": ".ogg", "audio/opus": ".ogg", "audio/wav": ".wav", "audio/x-wav": ".wav",
               "audio/webm": ".webm", "audio/amr": ".amr"}
LIMITE = 120  # segundos: si el espacio gratis está lleno puede haber fila


class VocesChatterbox:
    def __init__(self, muestras: MuestrasPostgres, espacio: str, token: str | None):
        self._muestras, self._espacio, self._token = muestras, espacio, token
        self._cliente: Client | None = None
        self._candado = threading.Lock()

    def clonar(self, nombre: str, archivos: list[ArchivoAudio]) -> str:
        # El modelo usa una sola muestra: la más larga suele ser la mejor.
        muestra = max(archivos, key=lambda a: len(a.datos))
        id_voz = PREFIJO + secrets.token_hex(12)
        self._muestras.guardar(id_voz, muestra)
        return id_voz

    def hablar(self, id_voz: str, texto: str) -> bytes:
        muestra = self._muestras.leer(id_voz)
        if not muestra:
            raise IaNoDisponible("No se encontró la muestra de esa voz.")
        sufijo = EXTENSIONES.get(muestra.tipo, os.path.splitext(muestra.nombre)[1] or ".mp3")
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = os.path.join(carpeta, "muestra" + sufijo)
            with open(ruta, "wb") as f:
                f.write(muestra.datos)
            salida = self._generar(texto, ruta)
        try:
            with open(salida, "rb") as f:
                return f.read()
        finally:
            try:
                os.remove(salida)
            except OSError:
                pass

    def _generar(self, texto: str, ruta: str) -> str:
        # Un reintento: la primera conexión con Hugging Face a veces tarda en responder.
        for intento in (1, 2):
            try:
                with self._candado:  # una frase a la vez: el espacio gratis tiene poca capacidad
                    trabajo = self._conectar().submit(
                        texto, "es", handle_file(ruta), 0.5, 0.8, 0, 0.5, api_name="/generate_tts_audio")
                    return trabajo.result(timeout=LIMITE)
            except Exception as e:  # el espacio puede estar dormido, lleno o sin cuota
                print("Voces gratis:", intento, type(e).__name__, str(e)[:300], flush=True)
                self._cliente = None
                if intento == 2:
                    raise IaNoDisponible("La IA de voces gratis está ocupada. Intenta en unos minutos.") from e
        raise AssertionError("inalcanzable")

    def borrar(self, id_voz: str) -> None:
        self._muestras.borrar(id_voz)

    def _conectar(self) -> Client:
        if self._cliente is None:
            self._cliente = Client(self._espacio, token=self._token or None, verbose=False,
                                   httpx_kwargs={"timeout": 60})
        return self._cliente
