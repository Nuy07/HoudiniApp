import type { DatosLlamada, Gatillo } from '../../dominio/modelos';
import type { AlmacenAudios, Avisador, ColeccionPerfiles, Notificable, Preferencias, RegistroEscapes } from '../../dominio/puertos';
import type { Escape, QueLanzar } from './Escape';

export class LlamadaFalsa implements Escape {
  readonly tipo = 'llamada';
  readonly prioridad = 2;
  private actual: DatosLlamada | null = null;
  private serie = 0;

  constructor(
    private readonly perfiles: ColeccionPerfiles,
    private readonly preferencias: Preferencias,
    private readonly historial: RegistroEscapes,
    private readonly avisos: Avisador,
    private readonly cambios: Notificable,
    private readonly audios: AlmacenAudios,
  ) {}

  get datos() { return this.actual; }
  get activo() { return this.actual !== null; }

  perfil(id = Number(this.preferencias.leer('perfil', '0'))) { return this.perfiles.paraLlamar(id); }

  iniciar(gatillo: Gatillo, que?: QueLanzar) {
    const p = typeof que === 'object' ? que.llamada : this.perfil(que);
    if (!p) return this.avisos.mostrar('Crea un perfil primero.');
    // Solo las voces guardadas pueden traer voz con IA o una voz del teléfono elegida.
    const guardada = p.voz && 'iaId' in p.voz ? p.voz : null;
    const iaId = guardada?.iaId ?? null;
    const guion = p.voz?.guion ?? ['Hola, ¿puedes hablar?'];
    this.actual = {
      id: ++this.serie, nombre: p.nombre, etiqueta: p.etiqueta, rate: p.voz?.rate ?? 1, pitch: p.voz?.pitch ?? 1, guion,
      audios: guion.map((t) => (iaId === null ? null : this.audios.ruta(iaId, t))), sistema: guardada?.sistema ?? null,
    };
    this.historial.registrar(this.tipo, gatillo, p.nombre);
  }
  detener() {
    this.actual = null;
    this.cambios.avisar();
  }
}
