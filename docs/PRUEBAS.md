# Plan y resultados de pruebas — ValoPlay

Estrategia por niveles: **unitarias (UT)**, **integración de API (IT)** y **sistema/manuales (ST)**. Ejecución: `python -m pytest -v` (salida completa en `resultados_pruebas.txt`).

**Resultado automatizado: 38 casos ejecutados, 38 aprobados, 0 fallidos.**

## 1. Pruebas automatizadas (pytest)

| ID | Nivel | Caso | Resultado esperado | Estado |
|---|---|---|---|---|
| UT-01 | UT | `normalize` ignora mayúsculas, tildes y símbolos (`KAY/O` = `kayo`) | Igualdad de cadenas normalizadas | ✅ |
| UT-02 | UT | `calc_score` baja 20 pts por fallo, mínimo 20 | 100/60/20/20 | ✅ |
| IT-01 | IT | Catálogo cargado desde snapshot | ≥20 agentes, >500 skins, todos con habilidades | ✅ |
| IT-02 | IT | Agente inexistente | 404 + `error` | ✅ |
| IT-03 | IT | Página principal | 200 y contiene "ValoPlay" | ✅ |
| IT-04 | IT | Ruleta: agentes únicos + desafío para 3 jugadores | 3 agentes distintos, todos con desafío | ✅ |
| IT-05 | IT | Ruleta respeta nombre/agente elegido; sin desafío | Jett asignado a Fran; el rival no repite | ✅ |
| IT-06 | IT | Filtro por rol | Todos "Duelista" | ✅ |
| IT-07 | IT | Validación de jugadores (0 y 11) | 400 | ✅ |
| IT-08 | IT | Historial de sorteos persistido | 1 registro | ✅ |
| IT-09 | IT | CRUD de desafíos propios | 201 / 409 duplicado / 400 corto / 204 / 404 base | ✅ |
| IT-10 a 13 | IT | Ganar al primer intento en los 4 modos | `won`, 100 pts, sin `answer` mientras se juega | ✅ ×4 |
| IT-14 a 17 | IT | Perder en los 4 modos | Una pista nueva por error; revela respuesta; no admite más intentos | ✅ ×4 |
| IT-18 | IT | La respuesta no se filtra durante el juego | `answer` ausente en la respuesta JSON | ✅ |
| IT-19 | IT | Modo inválido, partida inexistente, respuesta vacía | 400 / 404 / 400 | ✅ |
| IT-20 | IT | Rendirse + ranking | Puntaje 100 listado en ranking | ✅ |
| IT-21 | IT | Opciones de autocompletado | Incluye "Jett"; modo inválido → 400 | ✅ |
| IT-22 | IT | Kill feed: guardar, listar, borrar | 201 / headshot true / 204 / 404 | ✅ |
| IT-23 | IT | Kill feed: validaciones (vacío, sin killer, >12 filas) | 400 | ✅ |
| IT-24 | IT | Sala: flujo completo (crear, unirse, sala llena, turnos, chat, error pasa turno) | Reglas de turno y visibilidad correctas | ✅ |
| IT-25 | IT | Sala: acierto → ganador y revelación del agente propio | `winner`, `my_agent` visible solo al terminar | ✅ |
| IT-26 | IT | Sala: errores (código inexistente, token inválido, nombre vacío) | 404 / 403 / 400 | ✅ |

### Ampliación: aim trainer, exportación a .mov y proxy de imágenes

| ID | Nivel | Caso | Resultado esperado | Estado |
|---|---|---|---|---|
| UT-03 | UT | Fórmula del puntaje del aim (100 + bono − 25 por error, mínimo 0) | 0 / 200 / 100 / 0 | ✅ |
| IT-27 | IT | El servidor calcula el puntaje e ignora un `score` enviado por el cliente | Puntaje = fórmula; posición 1 | ✅ |
| IT-28 | IT | Ranking por dificultad y posición de un nuevo puntaje | Orden descendente; posición 2 | ✅ |
| IT-29 | IT | Rechazo de datos imposibles (dificultad inválida, demasiados objetivos, reacción < 80 ms, reacción > vida, tipos erróneos) | 400 | ✅ |
| IT-30 | IT | 0 aciertos y nombre vacío | Puntaje 0, "Anónimo" | ✅ |
| IT-31 | IT | `GET /api/aim/config` | 30 000 ms y 3 dificultades | ✅ |
| IT-32 | IT | Exportar: se envía un WebM real y se recibe un `.mov` | 200, `video/quicktime`, marca `qt` en el contenedor | ✅ |
| IT-33 | IT | Exportar con cuerpo vacío o basura | 400 / 500 con mensaje | ✅ |
| IT-34 | IT | Proxy de imágenes rechaza hosts ajenos, `http`, puertos, credenciales y `file://` | 400 | ✅ |
| IT-35 | IT | Proxy descarga una vez y luego usa la caché en disco | 1 descarga en 2 pedidos | ✅ |

## 2. Pruebas manuales (sistema / interfaz)

Ejecutadas en navegador (Chromium embebido) con el servidor local.

| ID | Pantalla | Pasos | Resultado esperado | Estado |
|---|---|---|---|---|
| ST-01 | Ruleta | Girar con 2 jugadores | Animación de ruleta y luego agente + desafío por jugador | ✅ Verificado |
| ST-02 | Adivina | Iniciar cada modo y fallar una vez | Aparece pista 2, toast "Incorrecto", sin errores de consola | ✅ Verificado |
| ST-03 | Kill feed | Guardar feed por defecto | Toast "Kill feed guardado" y tarjeta en la galería | ✅ Verificado |
| ST-04 | Duelo | Crear sala | Se muestra código de 4 letras y espera al rival | ✅ Verificado |
| ST-05 | Consola | Recorrer las 5 pantallas | 0 errores en consola | ✅ Verificado |
| ST-08 | Aim trainer | Jugar una partida completa (con un bot que dispara a los objetivos) | Cuenta regresiva, objetivos, HUD, resultado y fila en el ranking | ✅ Verificado (2335 pts, 25 aciertos) |
| ST-09 | Kill feed → video | Exportar un feed de 3 filas con agentes y armas | Se descarga `killfeed.mov` de 5,2 s, 1280×720, H.264; las kills entran en cascada con íconos | ✅ Verificado (fotograma extraído con ffmpeg) |
| ST-06 | Duelo (2 navegadores) | Unirse, chatear y arriesgar en ambos | Turnos y chat sincronizados | ⏳ Pendiente de ejecutar en la demo |
| ST-07 | Responsive | Ver en ancho de móvil | Sin scroll horizontal; controles accesibles | ⏳ Pendiente |

## 3. Defectos encontrados y corregidos durante el desarrollo

| # | Defecto | Causa | Corrección |
|---|---|---|---|
| D-01 | Las pistas del juego no se dibujaban (se mostraba texto) | `Array.flat()` aplanaba un solo nivel | `flat(Infinity)` en el helper `h()` |
| D-02 | El chat del duelo perdía lo escrito cada 2 s | El polling re-renderizaba siempre | Se re-renderiza solo si el estado cambió |
| D-03 | La pista "skin" del modo arma cambiaba entre consultas | Selección aleatoria en cada lectura | Selección determinista |
| D-04 | En modo Skin la silueta hacía imposible adivinar | Filtro de silueta aplicado a la imagen principal | Se muestra la skin a color |
| D-06 | La conversión a `.mov` fallaba con error 500 | El ffmpeg incluido (v9) ya no acepta `-vsync` | Se usa `-fps_mode cfr`; lo detectó la prueba con un WebM real |
| D-07 | El video exportado no tenía íconos de agentes ni armas | Las imágenes del CDN no cargaban con CORS en el canvas | Proxy `/api/img` same-origin con caché en disco |
| D-08 | La grabación quedaba trabada si la pestaña estaba oculta | El navegador pausa `requestAnimationFrame` | Bucle con temporizador de respaldo; si el video sale vacío se avisa y se descarga el `.webm`. Limitación: conviene mantener la pestaña visible |
| D-09 | Puntajes de 0 aciertos ensuciaban el ranking del aim | No se filtraban partidas sin aciertos | `hits > 0` en la consulta del ranking |
| D-10 | La prueba del proxy fallaba en la 2.ª corrida | Usaba la caché real de `instance/` y dejó un archivo falso | El fixture usa una caché temporal; la prueba es repetible |
| D-05 | Test de sala con aserciones vacías (`or True`) | Escritura apurada del caso | Reescrito con verificación real de quién ve qué |
