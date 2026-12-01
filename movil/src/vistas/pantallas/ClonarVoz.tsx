// Clonar la voz de alguien con IA, con su permiso, a partir de audios.
import { RecordingPresets, requestRecordingPermissionsAsync, setAudioModeAsync, useAudioRecorder, useAudioRecorderState } from 'expo-audio';
import { File } from 'expo-file-system';
import { useState } from 'react';
import { Text, TextInput, View } from 'react-native';
import type { ArchivoAudio } from '../../dominio/modelos';
import { duracion } from '../../dominio/textos';
import { e } from '../../estilos/comunes';
import { s } from '../../estilos/voces';
import { C } from '../../estilos/tema';
import { Mini, Primario } from '../componentes/botones';
import { Chips, Fila, Tarjeta } from '../componentes/cajas';
import { Interruptor } from '../componentes/entradas';
import { EsperaServidor } from '../componentes/EsperaServidor';
import { Nota, Texto, Titulo } from '../componentes/textos';
import { useApp } from '../contexto';
import { useConfirmar } from '../ganchos/useConfirmar';
import { useConsulta } from '../ganchos/useConsulta';

const MAXIMO_GRABACION = 180;
const EXTENSIONES: Record<string, string> = {
  'audio/mpeg': 'mp3', 'audio/mp4': 'm4a', 'audio/x-m4a': 'm4a', 'audio/aac': 'aac', 'audio/ogg': 'ogg', 'audio/opus': 'ogg',
  'audio/wav': 'wav', 'audio/x-wav': 'wav', 'audio/webm': 'webm', 'audio/amr': 'amr',
};
// Algunos selectores dan nombres sin extensión: el servicio de voz la usa para reconocer el formato.
function archivo(uri: string, nombre: string, tipo: string, n: number): ArchivoAudio {
  const t = tipo || 'audio/mpeg';
  const conExtension = /\.[a-z0-9]{2,4}$/i.test(nombre) && !nombre.includes(':');
  return { uri, nombre: conExtension ? nombre : `audio-${n}.${EXTENSIONES[t] ?? 'mp3'}`, tipo: t };
}

function Grabadora({ alTerminar }: { alTerminar: (a: ArchivoAudio) => void }) {
  const grabadora = useAudioRecorder(RecordingPresets.HIGH_QUALITY);
  const estado = useAudioRecorderState(grabadora, 500);
  const segundos = Math.floor(estado.durationMillis / 1000);
  const empezar = async () => {
    if (!(await requestRecordingPermissionsAsync()).granted) throw new Error('Sin permiso del micrófono no se puede grabar.');
    await setAudioModeAsync({ allowsRecording: true, playsInSilentMode: true });
    await grabadora.prepareToRecordAsync();
    grabadora.record({ forDuration: MAXIMO_GRABACION });
  };
  const terminar = async () => {
    await grabadora.stop();
    await setAudioModeAsync({ allowsRecording: false, playsInSilentMode: true });
    if (grabadora.uri) alTerminar({ uri: grabadora.uri, nombre: `grabacion-${Date.now()}.m4a`, tipo: 'audio/mp4' });
  };
  return estado.isRecording ? (
    <View style={s.grabando}>
      <View style={s.punto} />
      <Text style={[e.fuerte, e.crece]}>Grabando {duracion(segundos)}</Text>
      <Mini t="Terminar" tono="si" fn={terminar} />
    </View>
  ) : <Mini t="Grabar" fn={empezar} />;
}

function Muestras({ lista, poner }: { lista: ArchivoAudio[]; poner: (l: ArchivoAudio[]) => void }) {
  const elegir = async () => {
    const r = await File.pickFileAsync({ multipleFiles: true, mimeTypes: ['audio/*'] });
    if (r.canceled) return;
    poner([...lista, ...r.result.map((f, i) => archivo(f.uri, f.name, f.type, lista.length + i + 1))].slice(0, 6));
  };
  return (
    <Tarjeta titulo="1. Audios de la persona">
      <Nota>Basta un audio de 10 a 30 segundos de su voz, sin música ni ruido. Sirven notas de voz de WhatsApp.</Nota>
      <Chips>
        <Grabadora alTerminar={(a) => poner([...lista, a].slice(0, 6))} />
        <Mini t="Elegir audios" fn={elegir} />
      </Chips>
      {lista.map((a, i) => (
        <Fila key={a.uri} primera={i === 0} t={a.nombre}>
          <Mini t="Quitar" tono="peligro" fn={() => poner(lista.filter((x) => x !== a))} />
        </Fila>
      ))}
    </Tarjeta>
  );
}

function MisVoces({ vuelta }: { vuelta: number }) {
  const { vocesIA, avisos } = useApp();
  const confirmar = useConfirmar();
  const { datos, error, recargar } = useConsulta(() => vocesIA.listar(), [vuelta]);
  const borrar = (id: number, nombre: string) => confirmar(`¿Borrar la voz "${nombre}"? Se borra también de la nube.`, async () => {
    await vocesIA.borrar(id);
    avisos.mostrar('Voz borrada.');
    recargar();
  }, 'Borrar');
  return (
    <Tarjeta titulo="Tus voces con IA">
      {error !== '' || !datos ? <EsperaServidor error={error} reintentar={recargar} />
        : datos.length === 0 ? <Nota>Todavía no tienes voces con IA.</Nota>
          : datos.map((v, i) => (
            <Fila key={v.id} primera={i === 0} t={v.nombre} sub="Úsala desde Perfiles">
              <Mini t="Borrar" tono="peligro" fn={() => borrar(v.id, v.nombre)} />
            </Fila>
          ))}
    </Tarjeta>
  );
}

export function ClonarVoz() {
  const { cuenta, vocesIA, avisos, navegacion } = useApp();
  const [muestras, setMuestras] = useState<ArchivoAudio[]>([]);
  const [nombre, setNombre] = useState('');
  const [permiso, setPermiso] = useState(false);
  const [ocupado, setOcupado] = useState(false);
  const [vuelta, setVuelta] = useState(0);
  if (!cuenta.usuario) {
    return (
      <>
        <Titulo t="Voz con IA" sub="Clona una voz para tus llamadas falsas." />
        <Tarjeta>
          <Texto>Clonar voces usa la nube: inicia sesión primero.</Texto>
          <Chips><Mini t="Iniciar sesión" fn={() => navegacion.ir('complices')} /></Chips>
        </Tarjeta>
      </>
    );
  }
  const crear = async () => {
    if (!nombre.trim()) throw new Error('Ponle un nombre a la voz.');
    setOcupado(true);
    try {
      const listas = await vocesIA.clonar(nombre, permiso, muestras);
      avisos.mostrar(`Voz lista con ${listas} frases. Asígnala a un perfil.`);
      setMuestras([]);
      setNombre('');
      setPermiso(false);
      setVuelta((v) => v + 1);
    } finally { setOcupado(false); }
  };
  return (
    <>
      <Titulo t="Voz con IA" sub="Sube audios de alguien y la IA hablará con su voz en tus llamadas." />
      <Muestras lista={muestras} poner={setMuestras} />
      <Tarjeta titulo="2. Crear la voz">
        <TextInput style={e.campo} placeholder="Nombre, por ejemplo Mamá" placeholderTextColor={C.marcador} accessibilityLabel="Nombre de la voz"
          value={nombre} onChangeText={setNombre} maxLength={40} />
        <Interruptor t="Tengo el permiso de esta persona para clonar su voz" valor={permiso} fn={setPermiso} />
        <Nota>La voz solo suena dentro de tus llamadas falsas. Nunca la uses para engañar ni hacerte pasar por alguien.</Nota>
        <Primario t={ocupado ? 'Creando la voz… puede tardar unos minutos' : 'Crear voz'} ocupado={ocupado || !permiso || !muestras.length} fn={crear} />
      </Tarjeta>
      <MisVoces vuelta={vuelta} />
    </>
  );
}
