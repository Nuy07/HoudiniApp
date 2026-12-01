package expo.modules.gatillosfondo

import android.content.Context
import android.content.Intent
import android.net.Uri
import android.provider.Settings
import expo.modules.kotlin.modules.Module
import expo.modules.kotlin.modules.ModuleDefinition

class GatillosFondoModule : Module() {
  private val contexto: Context
    get() = requireNotNull(appContext.reactContext) { "La app aún no está lista." }

  override fun definition() = ModuleDefinition {
    Name("GatillosFondo")

    Function("configurar") { agitar: Boolean, umbral: Double, golpes: Int, volumen: Boolean ->
      val ajustes = Ajustes(contexto)
      ajustes.agitar = agitar
      ajustes.umbral = umbral.toFloat()
      ajustes.golpes = golpes
      ajustes.volumen = volumen
      // Al reiniciarse toma los ajustes nuevos.
      ServicioGatillos.detener(contexto)
      if (agitar) ServicioGatillos.iniciar(contexto)
    }

    Function("estado") {
      mapOf(
        "vigilando" to ServicioGatillos.activo,
        "accesibilidad" to accesibilidadActiva(),
        "encima" to Settings.canDrawOverlays(contexto),
      )
    }

    Function("abrirAccesibilidad") {
      contexto.startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
    }

    Function("pedirEncima") {
      val intent = Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:${contexto.packageName}"))
      contexto.startActivity(intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
    }

    Function("sobreBloqueo") { si: Boolean ->
      appContext.currentActivity?.let { a -> a.runOnUiThread { GatillosFondoPackage.sobreBloqueo(a, si) } }
    }
  }

  private fun accesibilidadActiva(): Boolean {
    val activos = Settings.Secure.getString(contexto.contentResolver, Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES) ?: return false
    val nuestro = "${contexto.packageName}/${AccesibilidadGatillos::class.java.name}"
    return activos.split(':').any { it.equals(nuestro, ignoreCase = true) }
  }
}
