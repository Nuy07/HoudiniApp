// Voces clonadas con IA: se crean en la nube y su audio se guarda en el teléfono.
import type { ArchivoAudio, Voz } from '../../dominio/modelos';
import type { AlmacenAudios, ColeccionVoces, Notificable, VocesRemotas } from '../../dominio/puertos';

const GUION = ['Hola, ¿me escuchas?', 'Necesito que vengas, por favor.', 'No es grave, pero sí es urgente.', '¿En cuánto tiempo llegas?', 'Gracias, aquí te espero.'];

export class ServicioVocesIA {
  private readonly preparando = new Set<number>();

  constructor(
    private readonly remotas: VocesRemotas,
    private readonly voces: ColeccionVoces,
    private readonly audios: AlmacenAudios,
    private readonly cambios: Notificable,
  ) {}

  listar() { return this.remotas.listar(); }

  // Crea la voz y una voz local que la usa, con su audio listo.
  async clonar(nombre: string, consentimiento: boolean, archivos: ArchivoAudio[]) {
    if (!consentimiento) throw new Error('Necesitas el permiso de la persona para clonar su voz.');
    if (!archivos.length) throw new Error('Graba o elige al menos un audio.');
    const v = await this.remotas.clonar(nombre.trim(), consentimiento, archivos);
    const voz = { nombre: `${v.nombre} (IA)`, rate: 1, pitch: 1, guion: GUION, iaId: v.id, sistema: null };
    const id = this.voces.agregar(voz);
    return this.preparar({ ...voz, id });
  }

  // Cuántas frases ya tienen audio.
  listas(v: Voz) { return v.iaId === null ? 0 : v.guion.filter((t) => this.audios.ruta(v.iaId!, t)).length; }
  estaPreparando(v: Voz) { return this.preparando.has(v.id); }

  // Descarga lo que falte. Devuelve cuántas frases quedaron listas.
  async preparar(v: Voz) {
    if (v.iaId === null || this.preparando.has(v.id)) return this.listas(v);
    this.preparando.add(v.id);
    this.cambios.avisar();
    try {
      for (const texto of v.guion) {
        if (!this.audios.ruta(v.iaId, texto)) await this.audios.guardar(v.iaId, texto, await this.remotas.audio(v.iaId, texto));
      }
    } finally {
      this.preparando.delete(v.id);
      this.cambios.avisar();
    }
    return this.listas(v);
  }

  async borrar(iaId: number) {
    await this.remotas.borrar(iaId);
    this.audios.borrarDe(iaId);
    // Las voces locales que la usaban vuelven a la voz del teléfono.
    for (const v of this.voces.listar().filter((x) => x.iaId === iaId)) this.voces.actualizar(v.id, { ...v, iaId: null });
  }
}
