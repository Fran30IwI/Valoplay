# Bitácora de avance (metodología incremental)

> Completá la columna **Fecha** con las fechas reales de tu cursada antes de entregar.

| Iteración | Fecha | Objetivo | Resultado |
|---|---|---|---|
| 1. Análisis y diseño | _completar_ | Definir problema, alcance, casos de uso, modelo de datos y arquitectura | Casos de uso, ER y arquitectura (`docs/uml/`) |
| 2. Base de datos y catálogo | _completar_ | Esquema SQLite y carga del catálogo desde valorant-api.com | 30 agentes, 21 armas, 1438 skins en snapshot local; `schema.sql` |
| 3. Backend: ruleta y desafíos | _completar_ | Sorteo con nombre/agente elegidos, filtro por rol, desafíos propios | Servicio `roulette` + 8 pruebas |
| 4. Backend: juegos de adivinar | _completar_ | 4 modos con pistas progresivas, puntaje y ranking, sin filtrar la respuesta | Servicio `games` + 12 pruebas |
| 5. Backend: kill feed y duelo 1v1 | _completar_ | Persistencia de feeds; salas con agente secreto, chat y turnos | Servicios `killfeed`, `rooms` + 6 pruebas |
| 6. Frontend | _completar_ | SPA en HTML/CSS/JS: 5 pantallas, animación de ruleta, polling del duelo | Verificado en navegador; defectos D-01 a D-04 corregidos |
| 7. Pruebas y documentación | _completar_ | Plan de pruebas, UML, README, ficha técnica, presentación | `docs/PRUEBAS.md`, 38/38 pruebas OK |
| 7b. Ampliación | _completar_ | Exportar kill feed a video .mov y aim trainer con ranking | Servicios `video`, `images`, `aim` + 10 pruebas; defectos D-06 a D-08 |
| 8. Entrega | _completar_ | Video demo, demo en vivo, despliegue en la nube (recomendado) | Pendiente |
