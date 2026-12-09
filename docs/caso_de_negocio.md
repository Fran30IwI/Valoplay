# Caso de negocio — ValoPlay

## Problema
Los grupos de amigos y las comunidades de Valorant (Discord, streamers) buscan formas de **romper la rutina de las partidas** y de generar contenido, pero las herramientas están dispersas: ruletas genéricas sin los agentes, quizzes aislados o editores de imágenes para armar un kill feed a mano.

## Solución
Una sola web, sin instalación para el jugador y sin cuentas, con cuatro experiencias:
sorteo de agentes con desafíos, juegos de adivinar (agente, habilidad, arma, skin), creador de kill feed y duelos 1 vs 1.

## Público objetivo
- Grupos de amigos que juegan en squad (16–30 años).
- Streamers y creadores de contenido que necesitan dinámicas con su comunidad.
- Comunidades de Discord que organizan eventos.

## Propuesta de valor
| Para el jugador | Para el creador/comunidad |
|---|---|
| Diversión inmediata, gratis, sin registrarse | Material de directo y retos para la audiencia |
| Datos siempre alineados al juego (30 agentes, 1438 skins) | Kill feeds personalizados para clips y miniaturas |
| Funciona en navegador, PC o móvil | Duelos y ranking que generan participación |

## Alternativas actuales
Ruletas web genéricas (sin contenido de Valorant), quizzes sueltos, editores de imágenes (trabajo manual). ValoPlay integra todo y se mantiene actualizado desde una API pública.

## Modelo de ingresos (hipótesis a validar)
Gratuito con publicidad discreta; versión "comunidad" con salas privadas, rankings persistentes y desafíos compartidos por servidor de Discord.

## Riesgos
- Propiedad intelectual de Riot Games: uso no comercial/educativo, sin afiliación declarada.
- Dependencia de valorant-api.com: mitigada con un snapshot local del catálogo.
- Sin autenticación: el ranking es abierto (mejora futura: cuentas).

## Hoja de ruta
Cuentas y rankings globales · salas con WebSockets · modo equipos · publicar en la nube con dominio propio.
