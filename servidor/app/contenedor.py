"""Arma todas las piezas. Es el único lugar que sabe qué clase concreta usa cada servicio."""
from app.configuracion import Configuracion
from app.dominio.contenido import VALIDADORES
from app.dominio.planes import ValidadorPlan
from app.infraestructura.base_datos import BaseDatos
from app.infraestructura.conexiones import ConexionesWebSocket
from app.infraestructura.huellas import HuellasScrypt
from app.infraestructura.ia_claude import PlanesClaude
from app.infraestructura.voces_chatterbox import VocesChatterbox
from app.infraestructura.voces_elevenlabs import VocesElevenLabs
from app.infraestructura.repositorios.alertas import AlertasPostgres
from app.infraestructura.repositorios.complices import ComplicesPostgres
from app.infraestructura.repositorios.muestras import MuestrasPostgres
from app.infraestructura.repositorios.respaldos import RespaldosPostgres
from app.infraestructura.repositorios.sesiones import SesionesPostgres
from app.infraestructura.repositorios.tienda import TiendaPostgres
from app.infraestructura.repositorios.usuarios import UsuariosPostgres
from app.infraestructura.repositorios.voces import VocesPostgres
from app.servicios.alertas import ServicioAlertas
from app.servicios.asistente import ServicioAsistente
from app.servicios.complices import ServicioComplices
from app.servicios.cuentas import ServicioCuentas
from app.servicios.limitadores import LimitadorIntentos, Pausa
from app.servicios.respaldos import ServicioRespaldos
from app.servicios.sesiones import ServicioSesiones
from app.servicios.tienda import ServicioTienda
from app.servicios.voces import ServicioVoces

DIA = 86400


class Contenedor:
    def __init__(self, configuracion: Configuracion):
        self.configuracion = configuracion
        self.bd = bd = BaseDatos(configuracion.url_bd, configuracion.conexiones)
        self.conexiones = ConexionesWebSocket()
        # Cada 10 minutos: 20 intentos por dirección y 60 por usuario.
        self.limite_direccion = LimitadorIntentos(maximo=20)

        self.sesiones = ServicioSesiones(SesionesPostgres(bd))
        # Por día: 3 clonaciones y 150 frases por persona, 1000 frases en total.
        c = configuracion
        voces = (VocesElevenLabs(c.clave_voces, c.modelo_voces) if c.clave_voces
                 else VocesChatterbox(MuestrasPostgres(bd), c.espacio_voces, c.token_hf) if c.espacio_voces else None)
        self.voces = ServicioVoces(
            voces, VocesPostgres(bd), LimitadorIntentos(maximo=3, ventana=DIA, aviso="Ya clonaste suficientes voces hoy."),
            LimitadorIntentos(maximo=150, ventana=DIA, aviso="Ya usaste tus frases de hoy con voz IA."),
            LimitadorIntentos(maximo=1000, ventana=DIA, aviso="Las voces con IA llegaron a su límite de hoy."))
        self.cuentas = ServicioCuentas(UsuariosPostgres(bd), self.sesiones, HuellasScrypt(),
                                       LimitadorIntentos(maximo=60), self.conexiones,
                                       limpiezas=[self.voces.borrar_todas])
        self.respaldos = ServicioRespaldos(RespaldosPostgres(bd))
        self.tienda = ServicioTienda(TiendaPostgres(bd), VALIDADORES)
        self.complices = ServicioComplices(ComplicesPostgres(bd), self.conexiones)
        self.alertas = ServicioAlertas(AlertasPostgres(bd), self.conexiones, Pausa(segundos=3))

        # Por día: 20 planes por persona y 300 en total.
        ia = PlanesClaude(configuracion.clave_ia, configuracion.modelo_ia) if configuracion.clave_ia else None
        self.asistente = ServicioAsistente(
            ia, ValidadorPlan(VALIDADORES["perfil"]),
            LimitadorIntentos(maximo=20, ventana=DIA, aviso="Ya usaste tus planes de hoy en la nube."),
            LimitadorIntentos(maximo=300, ventana=DIA, aviso="La IA en la nube llegó a su límite de hoy."))
