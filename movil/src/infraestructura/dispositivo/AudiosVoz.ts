// Audios de voz con IA guardados en el teléfono: la llamada funciona sin internet.
import { Directory, File, Paths } from 'expo-file-system';
import type { AlmacenAudios } from '../../dominio/puertos';

// Huella corta de la frase para el nombre del archivo (no es para seguridad).
function huella(texto: string) {
  let a = 0x811c9dc5;
  let b = 0x01000193;
  for (let i = 0; i < texto.length; i++) {
    const c = texto.charCodeAt(i);
    a = Math.imul(a ^ c, 16777619) >>> 0;
    b = Math.imul(b ^ c, 2246822519) >>> 0;
  }
  return a.toString(16) + b.toString(16);
}

export class AudiosVoz implements AlmacenAudios {
  private carpeta(iaId: number) { return new Directory(Paths.document, 'voces_ia', String(iaId)); }
  private archivo(iaId: number, texto: string) { return new File(this.carpeta(iaId), `${huella(texto)}.mp3`); }

  ruta(iaId: number, texto: string) {
    const f = this.archivo(iaId, texto);
    return f.exists ? f.uri : null;
  }
  async guardar(iaId: number, texto: string, audio: Uint8Array) {
    this.carpeta(iaId).create({ intermediates: true, idempotent: true });
    await this.archivo(iaId, texto).write(audio);
  }
  borrarDe(iaId: number) {
    const c = this.carpeta(iaId);
    if (c.exists) c.delete();
  }
}
