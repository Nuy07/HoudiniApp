from app.dominio.entidades import ArchivoAudio

from .base import RepositorioPostgres


class MuestrasPostgres(RepositorioPostgres):
    """Muestra de voz para los modelos que clonan en cada frase."""

    def guardar(self, id_voz: str, a: ArchivoAudio) -> None:
        self._ejecutar("INSERT INTO muestras_voz (id, nombre, tipo, audio) VALUES (%s, %s, %s, %s)",
                       (id_voz, a.nombre[:100], a.tipo[:60], a.datos))

    def leer(self, id_voz: str) -> ArchivoAudio | None:
        with self._bd.conexion() as db:
            f = db.execute("SELECT nombre, tipo, audio FROM muestras_voz WHERE id = %s", (id_voz,)).fetchone()
        return ArchivoAudio(f["nombre"], bytes(f["audio"]), f["tipo"]) if f else None

    def borrar(self, id_voz: str) -> None:
        self._ejecutar("DELETE FROM muestras_voz WHERE id = %s", (id_voz,))
