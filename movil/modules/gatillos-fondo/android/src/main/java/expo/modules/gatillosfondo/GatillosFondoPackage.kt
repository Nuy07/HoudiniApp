package expo.modules.gatillosfondo

import android.app.Activity
import android.content.Context
import android.content.Intent
import android.os.Build
import android.os.Bundle
import expo.modules.core.interfaces.Package
import expo.modules.core.interfaces.ReactActivityLifecycleListener

// Si la app se abre por un escape, la llamada aparece aunque el teléfono esté bloqueado.
class GatillosFondoPackage : Package {
  override fun createReactActivityLifecycleListeners(activityContext: Context): List<ReactActivityLifecycleListener> =
    listOf(object : ReactActivityLifecycleListener {
      private var actividad: Activity? = null

      override fun onCreate(activity: Activity, savedInstanceState: Bundle?) {
        actividad = activity
        revisar(activity, activity.intent)
      }

      override fun onNewIntent(intent: Intent): Boolean {
        actividad?.let { revisar(it, intent) }
        return false
      }
    })

  companion object {
    fun esEscape(intent: Intent?) = intent?.data?.let { it.scheme == "houdiniapp" && it.host == "escape" } == true

    fun revisar(activity: Activity, intent: Intent?) {
      if (esEscape(intent)) sobreBloqueo(activity, true)
    }

    fun sobreBloqueo(activity: Activity, si: Boolean) {
      if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O_MR1) {
        activity.setShowWhenLocked(si)
        activity.setTurnScreenOn(si)
      }
    }
  }
}
