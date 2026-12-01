// Puente con el módulo nativo modules/gatillos-fondo. En Expo Go no existe: entonces todo queda apagado.
import { requireOptionalNativeModule } from 'expo-modules-core';
import { Linking } from 'react-native';
import type { AjustesFondo, EstadoFondo, GatillosFondo } from '../../dominio/puertos';

type Nativo = {
  configurar(agitar: boolean, umbral: number, golpes: number, volumen: boolean): void;
  estado(): EstadoFondo;
  abrirAccesibilidad(): void;
  pedirEncima(): void;
  sobreBloqueo(si: boolean): void;
};

const ESCAPE = /^houdiniapp:\/\/escape\?gatillo=([a-z]+)/;

export class GatillosFondoNativo implements GatillosFondo {
  private readonly nativo = requireOptionalNativeModule<Nativo>('GatillosFondo');

  get disponible() { return this.nativo !== null; }
  configurar(a: AjustesFondo) { this.nativo?.configurar(a.agitar, a.umbral, a.golpes, a.volumen); }
  estado(): EstadoFondo { return this.nativo?.estado() ?? { vigilando: false, accesibilidad: false, encima: false }; }
  abrirAccesibilidad() { this.nativo?.abrirAccesibilidad(); }
  pedirEncima() { this.nativo?.pedirEncima(); }
  sobreBloqueo(si: boolean) { this.nativo?.sobreBloqueo(si); }

  // El servicio abre la app con houdiniapp://escape?gatillo=...
  alDisparar(fn: (gatillo: string) => void) {
    const revisar = (url?: string | null) => {
      const m = url?.match(ESCAPE);
      if (m) fn(m[1]);
    };
    Linking.getInitialURL().then(revisar, () => {});
    Linking.addEventListener('url', ({ url }) => revisar(url));
  }
}
