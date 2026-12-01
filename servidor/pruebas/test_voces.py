import unittest

import httpx

from app.api.middleware import MAX_AUDIOS, MAX_CUERPO, limite_para
from app.dominio.entidades import ArchivoAudio, Usuario, VozIA
from app.dominio.errores import DatosInvalidos, IaNoConfigurada, IaNoDisponible, NoEncontrado
from app.infraestructura.voces_chatterbox import VocesChatterbox
from app.infraestructura.voces_elevenlabs import VocesElevenLabs
from app.servicios.limitadores import LimitadorIntentos
from app.servicios.voces import ServicioVoces

ANA = Usuario(1, "ana")
AUDIO = ArchivoAudio("a.m4a", b"x" * 30_000, "audio/mp4")


class RepoFalso:
    def __init__(self):
        self.filas = {}

    def listar(self, yo):
        return [VozIA(i, n) for i, (u, n, _) in self.filas.items() if u == yo]

    def crear(self, yo, nombre, p):
        i = len(self.filas) + 1
        self.filas[i] = (yo, nombre, p)
        return VozIA(i, nombre)

    def del_usuario(self, yo, i):
        f = self.filas.get(i)
        return f[2] if f and f[0] == yo else None

    def borrar(self, yo, i):
        self.filas.pop(i, None)


class ProveedorFalso:
    def __init__(self):
        self.borradas, self.dichas = [], []

    def clonar(self, nombre, archivos):
        return f"p-{nombre}"

    def hablar(self, i, texto):
        self.dichas.append((i, texto))
        return b"mp3"

    def borrar(self, i):
        self.borradas.append(i)


def servicio(proveedor=None, frases=50):
    return ServicioVoces(proveedor, RepoFalso(), LimitadorIntentos(5), LimitadorIntentos(frases), LimitadorIntentos(99))


class Voces(unittest.TestCase):
    def test_clonar_y_hablar(self):
        p = ProveedorFalso()
        s = servicio(p)
        v = s.clonar(ANA, " Mamá ", True, [AUDIO])
        self.assertEqual(s.hablar(ANA, v.id, " Hola "), b"mp3")
        self.assertEqual(p.dichas, [("p-houdini-1-Mamá", "Hola")])
        with self.assertRaises(NoEncontrado):  # la voz de otra persona no se puede usar
            s.hablar(Usuario(2, "beto"), v.id, "Hola")
        s.borrar_todas(ANA)
        self.assertEqual(p.borradas, ["p-houdini-1-Mamá"])

    def test_reglas(self):
        s = servicio(ProveedorFalso())
        for args in (("Mamá", False, [AUDIO]), ("", True, [AUDIO]), ("Mamá", True, []),
                     ("Mamá", True, [ArchivoAudio("a.txt", b"x" * 30_000, "text/plain")]),
                     ("Mamá", True, [ArchivoAudio("a.m4a", b"x" * 100, "audio/mp4")])):
            with self.assertRaises(DatosInvalidos):
                s.clonar(ANA, *args)
        for n in range(3):
            s.clonar(ANA, f"v{n}", True, [AUDIO])
        with self.assertRaises(DatosInvalidos):
            s.clonar(ANA, "otra", True, [AUDIO])
        with self.assertRaises(IaNoConfigurada):
            servicio().clonar(ANA, "Mamá", True, [AUDIO])

    def test_limites(self):
        self.assertEqual(limite_para("POST", "/api/voces"), MAX_AUDIOS)
        self.assertEqual(limite_para("POST", "/api/login"), MAX_CUERPO)


class ElevenLabs(unittest.TestCase):
    def proveedor(self, responder):
        p = VocesElevenLabs("clave", "eleven_multilingual_v2")
        self.pedidos = []

        def manejar(r):
            self.pedidos.append(r)
            return responder(r)
        p._http = httpx.Client(base_url="https://api.elevenlabs.io/v1", headers={"xi-api-key": "clave"},
                               transport=httpx.MockTransport(manejar))
        return p

    def test_clonar_y_hablar(self):
        def responder(r):
            if r.url.path.endswith("/voices/add"):
                return httpx.Response(200, json={"voice_id": "abc", "requires_verification": False})
            return httpx.Response(200, content=b"ID3")
        p = self.proveedor(responder)
        self.assertEqual(p.clonar("n", [AUDIO]), "abc")
        self.assertIn(b'name="files"; filename="a.m4a"', self.pedidos[0].content)
        self.assertEqual(self.pedidos[0].headers["xi-api-key"], "clave")
        self.assertEqual(p.hablar("abc", "Hola"), b"ID3")
        self.assertEqual(self.pedidos[1].url.params["output_format"], "mp3_44100_64")

    def test_verificacion_y_errores(self):
        def responder(r):
            if r.method == "DELETE":
                return httpx.Response(200, json={"status": "ok"})
            return httpx.Response(200, json={"voice_id": "abc", "requires_verification": True})
        p = self.proveedor(responder)
        with self.assertRaises(IaNoDisponible):
            p.clonar("n", [AUDIO])
        self.assertEqual(self.pedidos[-1].method, "DELETE")
        for codigo in (401, 422, 429, 500):
            with self.assertRaises(IaNoDisponible):
                self.proveedor(lambda r, c=codigo: httpx.Response(c, json={})).clonar("n", [AUDIO])


class Chatterbox(unittest.TestCase):
    def test_clona_con_la_muestra_mas_larga(self):
        import os
        import tempfile
        guardadas = {}

        class Muestras:
            def guardar(self, i, a):
                guardadas[i] = a

            def leer(self, i):
                return guardadas.get(i)

            def borrar(self, i):
                guardadas.pop(i, None)

        pedidos = []

        class Trabajo:
            def __init__(self, salida):
                self.salida = salida

            def result(self, timeout):
                return self.salida

        class Cliente:
            def submit(self, texto, idioma, muestra, *resto, api_name):
                with open(muestra["path"], "rb") as f:
                    pedidos.append((texto, idioma, os.path.splitext(muestra["path"])[1], f.read(), api_name))
                salida = os.path.join(tempfile.mkdtemp(), "audio.wav")
                with open(salida, "wb") as f:
                    f.write(b"RIFFwav")
                return Trabajo(salida)

        p = VocesChatterbox(Muestras(), "espacio", None)
        p._cliente = Cliente()
        corta, larga = ArchivoAudio("a.ogg", b"o" * 10, "audio/ogg"), ArchivoAudio("b", b"m" * 99, "audio/mp4")
        i = p.clonar("Mamá", [corta, larga])
        self.assertEqual(guardadas[i], larga)
        self.assertEqual(p.hablar(i, "Hola"), b"RIFFwav")
        self.assertEqual(pedidos, [("Hola", "es", ".m4a", b"m" * 99, "/generate_tts_audio")])
        p.borrar(i)
        with self.assertRaises(IaNoDisponible):
            p.hablar(i, "Hola")

    def test_espacio_caido(self):
        class Muestras:
            def leer(self, i):
                return AUDIO

        class Cliente:
            def submit(self, *a, **k):
                raise ConnectionError("dormido")
        p = VocesChatterbox(Muestras(), "espacio", None)
        p._conectar = lambda: Cliente()  # sin internet en las pruebas
        with self.assertRaises(IaNoDisponible):
            p.hablar("x", "Hola")
        self.assertIsNone(p._cliente)  # se reconecta la próxima vez
