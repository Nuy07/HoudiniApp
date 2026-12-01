package expo.modules.gatillosfondo

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.provider.Settings
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat

// Abre la app en el escape. Si Android no deja abrirla desde segundo plano, la llamada llega como notificación.
object Disparador {
  private const val CANAL = "gatillos_escape"
  private const val ID = 7301

  fun lanzar(context: Context, gatillo: String, desdeAccesibilidad: Boolean = false) {
    val intent = Intent(Intent.ACTION_VIEW, Uri.parse("houdiniapp://escape?gatillo=$gatillo"))
      .setPackage(context.packageName)
      .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP)
    // Accesibilidad y "Mostrar sobre otras apps" permiten abrirla directo.
    if (desdeAccesibilidad || Settings.canDrawOverlays(context)) {
      try {
        context.startActivity(intent)
        return
      } catch (_: Exception) {
      }
    }
    notificar(context, intent)
  }

  private fun notificar(context: Context, intent: Intent) {
    val gestor = context.getSystemService(NotificationManager::class.java)
    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
      gestor.createNotificationChannel(NotificationChannel(CANAL, "Escape automático", NotificationManager.IMPORTANCE_HIGH))
    }
    val abrir = PendingIntent.getActivity(context, ID, intent, PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
    val aviso = NotificationCompat.Builder(context, CANAL)
      .setSmallIcon(android.R.drawable.sym_call_incoming)
      .setContentTitle("Llamada entrante")
      .setContentText("Toca para contestar")
      .setPriority(NotificationCompat.PRIORITY_MAX)
      .setCategory(NotificationCompat.CATEGORY_CALL)
      .setAutoCancel(true)
      .setContentIntent(abrir)
      .setFullScreenIntent(abrir, true) // con la pantalla apagada abre la llamada directo
      .build()
    try {
      NotificationManagerCompat.from(context).notify(ID, aviso)
    } catch (_: SecurityException) {
      // Sin permiso de notificaciones no hay forma de avisar.
    }
  }
}
