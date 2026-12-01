import type { Voz } from '../../dominio/modelos';
import type { ColeccionVoces, Nuevo } from '../../dominio/puertos';
import { RepositorioSqlite } from './RepositorioSqlite';

export type FilaVoz = { id: number; nombre: string; rate: number; pitch: number; guion: string; ia_id: number | null; sistema: string | null };

export class VocesSqlite extends RepositorioSqlite<Voz, FilaVoz> implements ColeccionVoces {
  protected readonly tabla = 'voces';
  protected aEntidad({ ia_id, ...f }: FilaVoz): Voz { return { ...f, guion: JSON.parse(f.guion), iaId: ia_id ?? null, sistema: f.sistema ?? null }; }
  protected aFila(v: Nuevo<Voz>) {
    return { nombre: v.nombre, rate: v.rate, pitch: v.pitch, guion: JSON.stringify(v.guion), ia_id: v.iaId, sistema: v.sistema };
  }
}
