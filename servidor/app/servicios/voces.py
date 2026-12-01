"""Voces clonadas con IA. Solo con permiso de la persona dueña de la voz, y solo para la llamada falsa."""
from collections.abc import Sequence

from app.dominio.entidades import ArchivoAudio, Usuario, VozIA
from app.dominio.errores import DatosInvalidos, IaNoConfigurada, NoEncontrado
from app.dominio.puertos import ProveedorVoces, RepositorioVocesIA
from app.dominio.texto import limpio

from .limitadores import LimitadorIntentos

MAX_VOCES = 3
MAX_ARCHIVOS = 6
MAX_ARCHIVO = 8_000_000
MIN_TOTAL = 20_000  # unos segundos de audio


class ServicioVoces:
    def __init__(self, proveedor: ProveedorVoces | None, voces: RepositorioVocesIA,
                 clonaciones: LimitadorIntentos, frases: LimitadorIntentos, total: LimitadorIntentos):
        self._proveedor, self._voces = proveedor, voces
        self._clonaciones, self._frases, self._total = clonaciones, frases, total

    def listar(self, yo: Usuario) -> list[VozIA]:
        return self._voces.listar(yo.id)

    def clonar(self, yo: Usuario, nombre: str, consentimiento: bool, archivos: Sequence[ArchivoAudio]) -> VozIA:
        proveedor = self._exigir()
        nombre = limpio(nombre, 40)
        if not nombre:
            raise DatosInvalidos("Ponle un nombre a la voz.")
        if not consentimiento:
            raise DatosInvalidos("Necesitas el permiso de la persona para clonar su voz.")
        if not 0 < len(archivos) <= MAX_ARCHIVOS:
            raise DatosInvalidos(f"Sube de 1 a {MAX_ARCHIVOS} audios.")
        if any(len(a.datos) > MAX_ARCHIVO or not a.tipo.startswith("audio/") for a in archivos):
            raise DatosInvalidos("Cada audio debe pesar menos de 8 MB.")
        if sum(len(a.datos) for a in archivos) < MIN_TOTAL:
            raise DatosInvalidos("Los audios son muy cortos. Graba al menos 10 segundos de voz clara.")
        if len(self._voces.listar(yo.id)) >= MAX_VOCES:
            raise DatosInvalidos(f"Puedes tener hasta {MAX_VOCES} voces con IA. Borra una primero.")
        self._clonaciones.contar(str(yo.id))
        id_proveedor = proveedor.clonar(f"houdini-{yo.id}-{nombre}", archivos)
        try:
            return self._voces.crear(yo.id, nombre, id_proveedor)
        except Exception:
            proveedor.borrar(id_proveedor)  # no dejar voces huérfanas
            raise

    def hablar(self, yo: Usuario, id_voz: int, texto: str) -> bytes:
        proveedor = self._exigir()
        texto = limpio(texto, 200)
        if not texto:
            raise DatosInvalidos("Falta la frase.")
        id_proveedor = self._voces.del_usuario(yo.id, id_voz)
        if not id_proveedor:
            raise NoEncontrado("Esa voz no existe.")
        self._frases.contar(str(yo.id))
        self._total.contar("todos")
        return proveedor.hablar(id_proveedor, texto)

    def borrar(self, yo: Usuario, id_voz: int) -> None:
        id_proveedor = self._voces.del_usuario(yo.id, id_voz)
        if not id_proveedor:
            raise NoEncontrado("Esa voz no existe.")
        if self._proveedor:
            self._proveedor.borrar(id_proveedor)
        self._voces.borrar(yo.id, id_voz)

    def borrar_todas(self, yo: Usuario) -> None:
        """Al eliminar la cuenta: las voces también se borran del proveedor."""
        if self._proveedor:
            for v in self._voces.listar(yo.id):
                id_proveedor = self._voces.del_usuario(yo.id, v.id)
                if id_proveedor:
                    self._proveedor.borrar(id_proveedor)

    def _exigir(self) -> ProveedorVoces:
        if self._proveedor is None:
            raise IaNoConfigurada("Las voces con IA no están activadas en el servidor.")
        return self._proveedor
