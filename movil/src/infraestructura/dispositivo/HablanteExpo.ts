import * as Speech from 'expo-speech';
import type { Hablante, VocesTelefono } from '../../dominio/puertos';

export class HablanteExpo implements Hablante {
  constructor(private readonly voces: VocesTelefono) {}

  decir(texto: string, tono: { rate: number; pitch: number; voz?: string | null }, alTerminar: () => void) {
    const voz = tono.voz || this.voces.mejor() || undefined;
    Speech.speak(texto, { language: 'es-MX', rate: tono.rate, pitch: tono.pitch, voice: voz, onDone: alTerminar, onError: alTerminar });
  }
  callar() { Speech.stop(); }
}
