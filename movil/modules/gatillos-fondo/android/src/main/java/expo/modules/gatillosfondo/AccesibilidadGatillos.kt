package expo.modules.gatillosfondo

import android.accessibilityservice.AccessibilityService
import android.view.KeyEvent
import android.view.accessibility.AccessibilityEvent

// Teclas de volumen: bajar, subir y bajar en menos de 2 segundos. El volumen sigue funcionando normal.
class AccesibilidadGatillos : AccessibilityService() {
  private val patron = intArrayOf(KeyEvent.KEYCODE_VOLUME_DOWN, KeyEvent.KEYCODE_VOLUME_UP, KeyEvent.KEYCODE_VOLUME_DOWN)
  private val teclas = ArrayDeque<Pair<Int, Long>>()

  override fun onKeyEvent(event: KeyEvent): Boolean {
    val volumen = event.keyCode == KeyEvent.KEYCODE_VOLUME_DOWN || event.keyCode == KeyEvent.KEYCODE_VOLUME_UP
    if (!volumen || event.action != KeyEvent.ACTION_DOWN || event.repeatCount > 0 || !Ajustes(this).volumen) return false
    val ahora = event.eventTime
    teclas.addLast(event.keyCode to ahora)
    while (teclas.size > patron.size) teclas.removeFirst()
    val completo = teclas.size == patron.size && ahora - teclas.first().second <= 2000 &&
      teclas.map { it.first }.toIntArray().contentEquals(patron)
    if (completo) {
      teclas.clear()
      Disparador.lanzar(this, "hardware", desdeAccesibilidad = true)
    }
    return false
  }

  override fun onAccessibilityEvent(event: AccessibilityEvent?) {}

  override fun onInterrupt() {}
}
