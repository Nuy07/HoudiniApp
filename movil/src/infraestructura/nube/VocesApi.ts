import { File } from 'expo-file-system';
import type { ArchivoAudio, VozIA } from '../../dominio/modelos';
import type { VocesRemotas } from '../../dominio/puertos';
import type { ClienteApi } from './ClienteApi';

// Clonar tarda: hay que subir los audios y que el servicio los procese.
const LIMITE_CLONAR = 180000;
const LIMITE_FRASE = 180000; // la IA gratis puede tener fila

export class VocesApi implements VocesRemotas {
  constructor(private readonly api: ClienteApi) {}

  listar() { return this.api.obtener<VozIA[]>('/voces'); }
  clonar(nombre: string, consentimiento: boolean, archivos: ArchivoAudio[]) {
    const form = new FormData();
    form.append('nombre', nombre);
    form.append('consentimiento', String(consentimiento));
    // El fetch de Expo lee cada parte con bytes(); el tipo se manda tal cual.
    for (const a of archivos) {
      const parte = { name: a.nombre, type: a.tipo, bytes: () => new File(a.uri).bytes() };
      form.append('archivos', parte as unknown as Blob);
    }
    return this.api.subir<VozIA>('/voces', form, LIMITE_CLONAR);
  }
  audio(id: number, texto: string) { return this.api.binario(`/voces/${id}/hablar`, { texto }, LIMITE_FRASE); }
  borrar(id: number) { return this.api.borrar(`/voces/${id}`); }
}
