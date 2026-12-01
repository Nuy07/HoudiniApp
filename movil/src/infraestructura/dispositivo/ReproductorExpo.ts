import { createAudioPlayer, type AudioPlayer } from 'expo-audio';
import type { Reproductor } from '../../dominio/puertos';

export class ReproductorExpo implements Reproductor {
  private actual: AudioPlayer | null = null;

  reproducir(uri: string, alTerminar: () => void) {
    this.parar();
    const p = createAudioPlayer(uri);
    this.actual = p;
    let listo = false;
    const fin = () => {
      if (listo) return;
      listo = true;
      alTerminar();
    };
    p.addListener('playbackStatusUpdate', (s) => { if (s.didJustFinish) fin(); });
    p.play();
  }

  parar() {
    this.actual?.remove();
    this.actual = null;
  }
}
