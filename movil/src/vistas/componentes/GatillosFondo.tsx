// Agitar con la app cerrada y teclas de volumen. Solo existe en el APK.
import { useEffect, useState } from 'react';
import { AppState } from 'react-native';
import type { Sensibilidad } from '../../dominio/modelos';
import { Mini } from './botones';
import { Chips, Par } from './cajas';
import { Interruptor, Opciones } from './entradas';
import { Nota } from './textos';
import { useApp } from '../contexto';

const NIVELES: [Sensibilidad, string][] = [['alta', 'Poco (2 sacudidas)'], ['media', 'Normal (3)'], ['baja', 'Fuerte (4)']];

// Los permisos se dan fuera de la app: al volver se revisan otra vez.
function useEstadoFondo() {
  const { fondo } = useApp();
  const [estado, setEstado] = useState(() => fondo.estado());
  useEffect(() => {
    const s = AppState.addEventListener('change', (a) => { if (a === 'active') setEstado(fondo.estado()); });
    const t = setInterval(() => setEstado(fondo.estado()), 3000);
    return () => { s.remove(); clearInterval(t); };
  }, []);
  return estado;
}

export function AjustesAgitar() {
  const { agitar } = useApp();
  return (
    <>
      <Interruptor t="Agitar el teléfono" valor={agitar.activado} fn={(si) => agitar.cambiar(si)} />
      {agitar.activado && <Opciones t="Cuánto hay que agitar" opciones={NIVELES} valor={agitar.sensibilidad} fn={(v) => agitar.cambiarSensibilidad(v as Sensibilidad)} />}
    </>
  );
}

export function AjustesFondo() {
  const { agitar, fondo } = useApp();
  const estado = useEstadoFondo();
  if (!fondo.disponible) return <Nota>Agitar con la app cerrada y las teclas de volumen funcionan en el APK, no en Expo Go.</Nota>;
  return (
    <>
      <Interruptor t="Funcionar con la app cerrada" valor={agitar.conAppCerrada} fn={(si) => agitar.cambiarFondo(si)} />
      <Interruptor t="Teclas de volumen: bajar, subir, bajar" valor={agitar.volumen} fn={(si) => agitar.cambiarVolumen(si)} />
      {agitar.volumen && !estado.accesibilidad && (
        <>
          <Nota>Activa "HoudiniApp: teclas de volumen" en Accesibilidad. Solo mira esas teclas: no lee tu pantalla.</Nota>
          <Chips><Mini t="Abrir Accesibilidad" tono="si" fn={() => fondo.abrirAccesibilidad()} /></Chips>
        </>
      )}
      {(agitar.conAppCerrada || agitar.volumen) && !estado.encima && (
        <>
          <Nota>Para que la llamada salga sola, permite "Mostrar sobre otras apps". Sin eso llega como notificación.</Nota>
          <Chips><Mini t="Dar permiso" fn={() => fondo.pedirEncima()} /></Chips>
        </>
      )}
      {agitar.activado && agitar.conAppCerrada && <Par a="Vigilando con la app cerrada" b={estado.vigilando ? 'Sí' : 'No'} />}
    </>
  );
}
