from app.dominio.entidades import VozIA

from .base import RepositorioPostgres


class VocesPostgres(RepositorioPostgres):
    def listar(self, yo: int) -> list[VozIA]:
        return self._todos(VozIA, "SELECT id, nombre FROM voces_ia WHERE usuario_id = %s ORDER BY id", (yo,))

    def crear(self, yo: int, nombre: str, id_proveedor: str) -> VozIA:
        return self._uno(VozIA, "INSERT INTO voces_ia (usuario_id, nombre, proveedor_id) VALUES (%s, %s, %s) RETURNING id, nombre",
                         (yo, nombre, id_proveedor))

    def del_usuario(self, yo: int, id_voz: int) -> str | None:
        with self._bd.conexion() as db:
            fila = db.execute("SELECT proveedor_id FROM voces_ia WHERE id = %s AND usuario_id = %s", (id_voz, yo)).fetchone()
        return fila["proveedor_id"] if fila else None

    def borrar(self, yo: int, id_voz: int) -> None:
        self._ejecutar("DELETE FROM voces_ia WHERE id = %s AND usuario_id = %s", (id_voz, yo))
