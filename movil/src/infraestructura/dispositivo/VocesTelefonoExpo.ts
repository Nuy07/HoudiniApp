// Voces en español que trae el teléfono. Se elige la más natural que funcione sin internet.
import * as Speech from 'expo-speech';
import type { VozTelefono, VocesTelefono } from '../../dominio/puertos';

const REGIONES: Record<string, string> = { mx: 'México', us: 'Latina', es: 'España', ar: 'Argentina', co: 'Colombia', cl: 'Chile', pe: 'Perú' };

export class VocesTelefonoExpo implements VocesTelefono {
  private voces: VozTelefono[] = [];

  async cargar() {
    const todas = await Speech.getAvailableVoicesAsync().catch(() => []);
    const contador: Record<string, number> = {};
    this.voces = todas
      .filter((v) => v.language.toLowerCase().startsWith('es'))
      .map((v) => {
        const region = v.language.toLowerCase().split(/[-_]/)[1] ?? '';
        const enLinea = /network/i.test(v.identifier);
        const natural = v.quality === Speech.VoiceQuality.Enhanced;
        return { v, region, enLinea, natural, puntos: (natural ? 4 : 0) + (enLinea ? 0 : 2) + ({ mx: 3, us: 2 }[region] ?? 0) };
      })
      .sort((a, b) => b.puntos - a.puntos || a.v.identifier.localeCompare(b.v.identifier))
      .map(({ v, region, enLinea, natural }) => {
        const nombre = REGIONES[region] ?? (region.toUpperCase() || 'Español');
        contador[nombre] = (contador[nombre] ?? 0) + 1;
        const detalles = [natural && 'natural', enLinea && 'con internet'].filter(Boolean).join(', ');
        return { id: v.identifier, nombre: `${nombre} ${contador[nombre]}${detalles ? ` (${detalles})` : ''}` };
      });
  }

  get lista() { return this.voces; }
  mejor() { return this.voces[0]?.id ?? null; }
}
