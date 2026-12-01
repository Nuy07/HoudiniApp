package expo.modules.gatillosfondo

import android.content.Context

// Lo que eligió la persona. Se guarda para que el servicio lo lea aunque la app esté cerrada.
class Ajustes(context: Context) {
  private val prefs = context.getSharedPreferences("gatillos_fondo", Context.MODE_PRIVATE)

  var agitar: Boolean
    get() = prefs.getBoolean("agitar", false)
    set(v) = prefs.edit().putBoolean("agitar", v).apply()
  var umbral: Float
    get() = prefs.getFloat("umbral", 2.0f)
    set(v) = prefs.edit().putFloat("umbral", v).apply()
  var golpes: Int
    get() = prefs.getInt("golpes", 3)
    set(v) = prefs.edit().putInt("golpes", v).apply()
  var volumen: Boolean
    get() = prefs.getBoolean("volumen", false)
    set(v) = prefs.edit().putBoolean("volumen", v).apply()
}
