"""Voces con IA de ElevenLabs. La clave vive en el servidor: nunca llega al teléfono."""
import httpx

from app.dominio.entidades import ArchivoAudio
from app.dominio.errores import IaNoDisponible

BASE = "https://api.elevenlabs.io/v1"


class VocesElevenLabs:
    def __init__(self, clave: str, modelo: str):
        self._modelo = modelo
        self._http = httpx.Client(base_url=BASE, headers={"xi-api-key": clave}, timeout=60)

    def clonar(self, nombre: str, archivos: list[ArchivoAudio]) -> str:
        r = self._pedir("clonar", "POST", "/voices/add",
                        data={"name": nombre, "remove_background_noise": "true",
                              "description": "Voz clonada con permiso desde HoudiniApp"},
                        files=[("files", (a.nombre, a.datos, a.tipo)) for a in archivos])
        d = r.json()
        if d.get("requires_verification") or d.get("library_voice_match"):
            # Se parece a una voz protegida o a alguien conocido: no se usa.
            self.borrar(d["voice_id"])
            raise IaNoDisponible("Esa voz no se puede clonar sin verificación. Usa grabaciones de otra persona.")
        return d["voice_id"]

    def hablar(self, id_voz: str, texto: str) -> bytes:
        r = self._pedir("hablar", "POST", f"/text-to-speech/{id_voz}", params={"output_format": "mp3_44100_64"},
                        json={"text": texto, "model_id": self._modelo,
                              "voice_settings": {"stability": 0.45, "similarity_boost": 0.8}})
        return r.content

    def borrar(self, id_voz: str) -> None:
        try:
            self._pedir("borrar", "DELETE", f"/voices/{id_voz}")
        except IaNoDisponible:
            pass  # ya no existía o el servicio falló: queda en los registros

    def _pedir(self, accion: str, metodo: str, ruta: str, **k) -> httpx.Response:
        try:
            r = self._http.request(metodo, ruta, **k)
        except httpx.HTTPError as e:
            raise IaNoDisponible("El servicio de voces no responde. Intenta en un momento.") from e
        if r.is_success:
            return r
        # El detalle queda en los registros de Render; a la persona solo un mensaje claro.
        print(f"Voces ({accion}):", r.status_code, r.text[:300], flush=True)
        if r.status_code == 429:
            raise IaNoDisponible("El servicio de voces está ocupado. Intenta en un momento.")
        if accion == "clonar" and r.status_code in (401, 403):
            raise IaNoDisponible("El plan de voces del servidor no permite clonar. Se necesita ElevenLabs Starter.")
        if accion == "clonar" and r.status_code in (400, 422):
            raise IaNoDisponible("No se pudo usar esos audios. Prueba con grabaciones más claras.")
        raise IaNoDisponible("El servicio de voces no está disponible.")
