package expo.modules.gatillosfondo

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent

// Al encender el teléfono, vuelve a vigilar si estaba activado.
class ArranqueReceiver : BroadcastReceiver() {
  override fun onReceive(context: Context, intent: Intent) {
    if (intent.action == Intent.ACTION_BOOT_COMPLETED && Ajustes(context).agitar) {
      try {
        ServicioGatillos.iniciar(context)
      } catch (_: Exception) {
        // Algunos fabricantes no lo permiten al arrancar: se inicia al abrir la app.
      }
    }
  }
}
