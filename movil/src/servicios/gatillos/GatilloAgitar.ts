// Agitar el teléfono. Con el APK lo vigila un servicio nativo, aunque la app esté cerrada.
import { Rafaga } from '../../dominio/rafaga';
import type { Acelerometro, Detener, GatillosFondo, Preferencias } from '../../dominio/puertos';

import type { Sensibilidad } from '../../dominio/modelos';
// Fuerza en g y cuántas sacudidas seguidas.
const NIVELES: Record<Sensibilidad, { umbral: number; golpes: number }> = {
  alta: { umbral: 1.6, golpes: 2 },
  media: { umbral: 1.9, golpes: 3 },
  baja: { umbral: 2.4, golpes: 4 },
};
const SEPARACION = 150;

export class GatilloAgitar {
  private detener: Detener | null = null;

  constructor(
    private readonly acelerometro: Acelerometro,
    private readonly fondo: GatillosFondo,
    private readonly preferencias: Preferencias,
    private readonly alAgitar: () => void,
  ) {}

  get activado() { return this.preferencias.leer('agitar', '0') === '1'; }
  get conAppCerrada() { return this.fondo.disponible && this.preferencias.leer('fondo', '1') === '1'; }
  get volumen() { return this.preferencias.leer('volumen', '0') === '1'; }
  get sensibilidad(): Sensibilidad {
    const s = this.preferencias.leer('sensibilidad', 'media');
    return s === 'alta' || s === 'baja' ? s : 'media';
  }

  iniciar() { this.aplicar().catch(() => {}); }

  async cambiar(si: boolean) {
    this.preferencias.guardar('agitar', si ? 1 : 0);
    await this.aplicar().catch((e) => { this.preferencias.guardar('agitar', 0); throw e; });
  }
  async cambiarFondo(si: boolean) { this.preferencias.guardar('fondo', si ? 1 : 0); await this.aplicar(); }
  async cambiarSensibilidad(s: Sensibilidad) { this.preferencias.guardar('sensibilidad', s); await this.aplicar(); }
  async cambiarVolumen(si: boolean) { this.preferencias.guardar('volumen', si ? 1 : 0); await this.aplicar(); }

  // Solo uno vigila: el servicio nativo o, si no está, la app abierta.
  private async aplicar() {
    this.detener?.();
    this.detener = null;
    const { umbral, golpes } = NIVELES[this.sensibilidad];
    const nativo = this.activado && this.conAppCerrada;
    if (this.fondo.disponible) this.fondo.configurar({ agitar: nativo, umbral, golpes, volumen: this.volumen });
    if (!this.activado || nativo) return;
    if (!(await this.acelerometro.disponible())) throw new Error('Este teléfono no tiene acelerómetro.');
    if (!(await this.acelerometro.permiso())) throw new Error('No se dio permiso a los sensores.');
    const sacudida = new Rafaga(golpes, 1500, this.alAgitar);
    let ultimo = 0;
    this.detener = this.acelerometro.oir(({ x, y, z }) => {
      if (Math.hypot(x, y, z) > umbral && Date.now() - ultimo > SEPARACION) { ultimo = Date.now(); sacudida.contar(); }
    });
  }
}
