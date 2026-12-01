// Va diciendo el guion, con una pausa entre frases para que puedas "responder".
// Si la frase tiene audio de voz con IA lo reproduce; si no, la lee la voz del teléfono.
import type { DatosLlamada } from '../../dominio/modelos';
import type { Detener, Hablante, Reproductor } from '../../dominio/puertos';

const ANTES = 700;
const ENTRE_FRASES = 2500;

export class Narrador {
  constructor(private readonly hablante: Hablante, private readonly reproductor: Reproductor) {}

  narrar(p: DatosLlamada): Detener {
    let vivo = true;
    let espera: ReturnType<typeof setTimeout>;
    const decir = (i: number) => {
      if (!vivo || i >= p.guion.length) return;
      const seguir = () => { if (vivo) espera = setTimeout(() => decir(i + 1), ENTRE_FRASES); };
      const audio = p.audios[i];
      if (audio) this.reproductor.reproducir(audio, seguir);
      else this.hablante.decir(p.guion[i], { rate: p.rate, pitch: p.pitch, voz: p.sistema }, seguir);
    };
    espera = setTimeout(() => decir(0), ANTES);
    return () => { vivo = false; clearTimeout(espera); this.hablante.callar(); this.reproductor.parar(); };
  }
}
