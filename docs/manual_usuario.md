# Manual de usuario — ValoPlay

Para quien no programa. Necesitás Python instalado y seguir la guía de instalación del [README](../README.md). Después, abrí **http://127.0.0.1:5000** en el navegador.

## Ruleta
1. Escribí el nombre de cada jugador (hasta 10). Con **+ Jugador** sumás más.
2. En el desplegable elegí un agente concreto o dejá **🎲 Aleatorio**.
3. Opcional: filtrá por rol, marcá **Sin repetir** y **Con desafío**.
4. Tocá **Girar**. Cada jugador recibe agente y desafío (ej.: "Solo Sheriff").
5. Abajo podés **agregar desafíos propios** y ver los últimos sorteos.

## Adivina
1. Escribí tu nombre y elegí **Agente, Habilidad, Arma o Skin**. Tocá **Empezar**.
2. Escribí tu respuesta (aparecen sugerencias) y presioná Enter.
3. Tenés 5 intentos; cada error muestra una pista nueva. Más rápido, más puntos (hasta 100).
4. **Rendirme** revela la respuesta. El ranking muestra los mejores por modo.

## Kill feed
1. Completá cada fila: tu nombre, agente, arma, víctima, equipos, headshot y wallbang.
2. La **vista previa** se actualiza sola. **+ Fila** agrega (máx. 12).
3. **Guardar feed** lo deja en la galería, desde donde podés **Editar copia** o **Borrar**.

## Exportar el kill feed a video
1. Armá el feed y bajá hasta la sección **Video**.
2. **▶ Reproducir** muestra la animación sin grabar. Elegí **Fondo oscuro** o **Fondo verde** (para sacarlo con chroma key en tu editor).
3. Tocá **🎬 Exportar .mov**: se graba la animación (unos 5 s), se convierte y se descarga `killfeed.mov`.
4. **No cambies de pestaña mientras graba.** Si el servidor no pudiera convertir, se descarga un `.webm`.

## Aim trainer
1. Escribí tu nombre y elegí **Fácil, Normal o Difícil**.
2. Hacé clic en el área negra: cuenta regresiva de 3 s y empieza.
3. Disparale (clic) a cada objetivo antes de que se agote el aro dorado. Acertar suma 100 puntos más un bono por rapidez; un clic fuera del objetivo resta 25.
4. Al terminar ves puntaje, precisión, reacción media y tu puesto en el ranking.

## Duelo 1v1
1. Escribí tu nombre. El jugador A toca **Crear** y pasa el código de 4 letras.
2. El jugador B escribe el código y toca **Entrar**.
3. **Cada uno ve el agente del rival, no el propio.** Por chat hacé preguntas de sí/no ("¿Es duelista?") y respondé las del rival con sinceridad.
4. En tu turno elegí un agente y **Confirmar**. Si fallás, pasa el turno; el primero que acierta gana.

**Jugar desde dos dispositivos:** ejecutá con `$env:HOST="0.0.0.0"; python run.py` y el segundo jugador entra a `http://IP-de-tu-PC:5000`.
