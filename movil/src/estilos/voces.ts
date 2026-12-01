import { StyleSheet } from 'react-native';
import { C } from './tema';

export const s = StyleSheet.create({
  grabando: { flexDirection: 'row', alignItems: 'center', gap: 10, flexGrow: 1 },
  punto: { width: 12, height: 12, borderRadius: 6, backgroundColor: C.rojo },
});
