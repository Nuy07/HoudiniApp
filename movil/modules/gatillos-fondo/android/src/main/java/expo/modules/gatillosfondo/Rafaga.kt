package expo.modules.gatillosfondo

// "n" eventos en menos de "ventana" milisegundos. Después descansa para no repetir.
class Rafaga(private val n: Int, private val ventana: Long, private val descanso: Long = 4000) {
  private val tiempos = ArrayDeque<Long>()
  private var hasta = 0L

  fun contar(ahora: Long): Boolean {
    if (ahora < hasta) return false
    tiempos.addLast(ahora)
    while (tiempos.isNotEmpty() && ahora - tiempos.first() > ventana) tiempos.removeFirst()
    if (tiempos.size < n) return false
    tiempos.clear()
    hasta = ahora + descanso
    return true
  }
}
