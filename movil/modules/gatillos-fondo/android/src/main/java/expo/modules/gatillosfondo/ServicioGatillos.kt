package expo.modules.gatillosfondo

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.hardware.Sensor
import android.hardware.SensorEvent
import android.hardware.SensorEventListener
import android.hardware.SensorManager
import android.os.Build
import android.os.IBinder
import android.os.PowerManager
import androidx.core.app.NotificationCompat
import androidx.core.app.ServiceCompat
import androidx.core.content.ContextCompat
import kotlin.math.sqrt

// Servicio en primer plano: detecta cuando se agita el teléfono, aunque la app esté cerrada.
class ServicioGatillos : Service(), SensorEventListener {
  private var sensores: SensorManager? = null
  private var despierto: PowerManager.WakeLock? = null
  private var rafaga = Rafaga(3, 1500)
  private var umbral = 2.0f
  private var ultimo = 0L

  override fun onBind(intent: Intent?): IBinder? = null

  override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
    val ajustes = Ajustes(this)
    if (!ajustes.agitar) {
      stopSelf()
      return START_NOT_STICKY
    }
    mostrarAviso()
    umbral = ajustes.umbral
    rafaga = Rafaga(ajustes.golpes, 1500)
    if (sensores == null) {
      val gestor = getSystemService(Context.SENSOR_SERVICE) as SensorManager
      gestor.getDefaultSensor(Sensor.TYPE_ACCELEROMETER)?.let { gestor.registerListener(this, it, SensorManager.SENSOR_DELAY_GAME) }
      sensores = gestor
      // Con la pantalla apagada el sensor solo sigue si el procesador no se duerme.
      despierto = (getSystemService(Context.POWER_SERVICE) as PowerManager)
        .newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "houdini:agitar").apply { acquire() }
    }
    activo = true
    return START_STICKY
  }

  override fun onSensorChanged(e: SensorEvent) {
    val (x, y, z) = e.values
    val fuerza = sqrt(x * x + y * y + z * z) / SensorManager.GRAVITY_EARTH
    val ahora = System.currentTimeMillis()
    if (fuerza < umbral || ahora - ultimo < 150) return
    ultimo = ahora
    if (rafaga.contar(ahora)) Disparador.lanzar(this, "agitar")
  }

  override fun onAccuracyChanged(sensor: Sensor?, accuracy: Int) {}

  override fun onDestroy() {
    sensores?.unregisterListener(this)
    sensores = null
    despierto?.let { if (it.isHeld) it.release() }
    despierto = null
    activo = false
    super.onDestroy()
  }

  private fun mostrarAviso() {
    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
      getSystemService(NotificationManager::class.java)
        .createNotificationChannel(NotificationChannel(CANAL, "Gatillos activos", NotificationManager.IMPORTANCE_LOW))
    }
    val abrir = packageManager.getLaunchIntentForPackage(packageName)?.let {
      PendingIntent.getActivity(this, 0, it, PendingIntent.FLAG_IMMUTABLE)
    }
    val aviso: Notification = NotificationCompat.Builder(this, CANAL)
      .setSmallIcon(android.R.drawable.ic_lock_idle_alarm)
      .setContentTitle("HoudiniApp está lista")
      .setContentText("Agita el teléfono para activar tu escape")
      .setOngoing(true)
      .setSilent(true)
      .setContentIntent(abrir)
      .build()
    val tipo = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.UPSIDE_DOWN_CAKE) ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE else 0
    ServiceCompat.startForeground(this, ID, aviso, tipo)
  }

  companion object {
    private const val CANAL = "gatillos_activos"
    private const val ID = 7300
    var activo = false
      private set

    fun iniciar(context: Context) {
      ContextCompat.startForegroundService(context, Intent(context, ServicioGatillos::class.java))
    }

    fun detener(context: Context) {
      context.stopService(Intent(context, ServicioGatillos::class.java))
    }
  }
}
