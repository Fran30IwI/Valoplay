# ValoPlay

Aplicación web full stack con juegos y herramientas para fans de **Valorant**: ruleta de agentes con desafíos, creador de kill feed, juegos de adivinar (agente, habilidad, arma y skin) y duelos 1 vs 1 por código de sala.

> Proyecto final de la Tecnicatura. Proyecto educativo **no oficial**: datos e imágenes provistos por [valorant-api.com](https://valorant-api.com). VALORANT y sus personajes son propiedad de Riot Games, Inc.

## Documentación

| Documento | Contenido |
|---|---|
| [`docs/caso_de_negocio.md`](docs/caso_de_negocio.md) | Problema, público, propuesta de valor, riesgos |
| [`docs/manual_usuario.md`](docs/manual_usuario.md) | Manual paso a paso para usuarios |
| [`docs/bitacora.md`](docs/bitacora.md) | Bitácora de avance por iteración |
| [`docs/PRUEBAS.md`](docs/PRUEBAS.md) | Plan y resultados de pruebas |
| [`docs/uml/`](docs/uml) | Diagramas UML |
| [`IA_USO.md`](IA_USO.md) | Herramientas de IA utilizadas |

## Funcionalidades

| Módulo | Qué hace |
|---|---|
| 🎰 **Ruleta** | Cargás los jugadores, elegís el nombre y, opcionalmente, el agente de cada uno (o queda 🎲 aleatorio). Filtro por rol, sin repetir agentes, desafío aleatorio por jugador, desafíos propios y historial. |
| 🧠 **Adivina** | Cuatro modos: **agente**, **habilidad**, **arma** y **skin**. 5 intentos, cada error revela una pista nueva. Puntaje (100 − 20 por fallo) y ranking por modo. La respuesta nunca viaja al navegador mientras se juega. |
| 💀 **Kill feed** | Armás un feed con tu nombre, el del rival, agentes, arma, headshot y wallbang. Vista previa en vivo, guardado y galería. **Exporta un video .mov** (1280×720, 30 fps) con las kills entrando una por una; con opción de fondo verde para chroma key. |
| 🎯 **Aim trainer** | 30 segundos de objetivos que aparecen y desaparecen; hay que dispararles. 3 dificultades (tamaño, duración y frecuencia). Puntaje: 100 por acierto + hasta 100 por rapidez − 25 por clic errado. Ranking por dificultad. El puntaje lo calcula el servidor y rechaza resultados imposibles. |
| ⚔️ **Duelo 1v1** | Creás una sala (código de 4 letras). Cada jugador ve **solo el agente del rival**; por chat se hacen preguntas de sí/no y, en su turno, cada uno arriesga cuál es el suyo. |

## Stack y paradigmas

- **Backend:** Python 3 + Flask (API REST JSON). Programación orientada a objetos (modelos, servicios) y funcional (servicios sin estado).
- **Base de datos:** SQLite (14 tablas, claves foráneas, índices). El esquema está en `app/schema.sql`.
- **Frontend:** HTML5 + CSS3 + JavaScript vanilla (SPA con router por hash, sin frameworks).
- **Pruebas:** pytest (38 casos automatizados) + pruebas manuales documentadas en `docs/PRUEBAS.md`.
- **Datos:** catálogo de valorant-api.com, guardado como *snapshot* local (`data/valorant_snapshot.json`) para que la app funcione sin internet (las imágenes sí se cargan desde la CDN).
- Sin hardware especializado: corre en cualquier PC con Python.

## Instalación y uso

Requisitos: **Python 3.10 o superior**.

```powershell
# 1. Entrar a la carpeta del proyecto
cd valoplay

# 2. (Opcional) entorno virtual
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar
python run.py
```

Abrí <http://127.0.0.1:5000>. La primera vez se crea `instance/valoplay.db` y se carga el catálogo automáticamente.

En Linux/macOS: `source .venv/bin/activate` en lugar del paso 2.

### Variables de entorno (opcionales)

| Variable | Default | Descripción |
|---|---|---|
| `HOST` | `127.0.0.1` | Usá `0.0.0.0` para jugar un duelo desde otro dispositivo de la misma red. |
| `PORT` | `5000` | Puerto. |
| `DEBUG` | — | `1` activa el modo debug de Flask. |
| `VALOPLAY_SECRET` | `dev` | Clave secreta de Flask. |

### Guía rápida de uso

1. **Ruleta:** completá los nombres, elegí agente o dejá aleatorio, tocá **Girar**. Podés agregar desafíos propios abajo.
2. **Adivina:** elegí el modo, escribí tu nombre (para el ranking) y tocá **Empezar**. Escribí tu respuesta (hay autocompletado) y presioná Enter.
3. **Kill feed:** completá las filas, mirá la vista previa y tocá **Guardar feed**. Con **Exportar .mov** se graba la animación y se descarga el video (mantené la pestaña visible mientras graba, unos 5 segundos).
4. **Aim trainer:** elegí dificultad, hacé clic en el área de juego, esperá la cuenta regresiva y disparales a los objetivos durante 30 segundos.
5. **Duelo:** el jugador A toca **Crear** y le pasa el código al jugador B, que toca **Entrar**. Cada uno ve el agente del otro y juegan por turnos.

### Actualizar el catálogo (nuevos agentes/skins)

```powershell
python scripts/update_snapshot.py   # descarga el catálogo actualizado
```

Luego borrá `instance/valoplay.db` para que se recargue.

## Pruebas

```powershell
python -m pytest -v
```

Resultado de la última corrida: `docs/resultados_pruebas.txt` (38 passed). El plan completo (automatizadas + manuales) está en [`docs/PRUEBAS.md`](docs/PRUEBAS.md).

## Estructura

```
valoplay/
├── run.py                    # punto de entrada
├── requirements.txt
├── data/valorant_snapshot.json
├── app/
│   ├── __init__.py           # create_app (factory)
│   ├── db.py, schema.sql     # SQLite
│   ├── models.py             # Agent, Ability, Weapon, Skin
│   ├── routes/               # api.py (REST) · pages.py
│   ├── services/             # catalog, games, roulette, rooms, killfeed, aim, video, images, sync
│   ├── templates/index.html
│   └── static/               # css/style.css · js/app.js
├── tests/test_api.py
├── scripts/update_snapshot.py
└── docs/                     # UML, pruebas, generadores de diagramas
```

## API REST (resumen)

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/catalog` | Agentes (con habilidades), armas, roles |
| POST | `/api/roulette/spin` | Sortea agentes y desafíos |
| GET/POST/DELETE | `/api/challenges` | Gestión de desafíos |
| POST | `/api/games` | Inicia partida `{mode, nickname}` |
| POST | `/api/games/{id}/guess` · `/giveup` | Intentar / rendirse |
| GET | `/api/games/{mode}/options` · `/api/ranking` | Autocompletado / ranking |
| GET/POST/DELETE | `/api/killfeeds` | Kill feeds guardados |
| POST | `/api/killfeeds/export-mov` | Recibe el WebM grabado y devuelve un `.mov` (H.264) |
| GET | `/api/aim/config` · `/api/aim/ranking?difficulty=` | Parámetros del juego / ranking |
| POST | `/api/aim/scores` | Envía reacciones y errores; el servidor calcula el puntaje |
| GET | `/api/img?url=` | Proxy con caché de imágenes de media.valorant-api.com |
| POST | `/api/rooms` · `/api/rooms/{code}/join` | Crear / unirse a sala |
| GET | `/api/rooms/{code}?token=` | Estado de la sala (polling) |
| POST | `/api/rooms/{code}/say` · `/guess` · `/pass` | Chat, arriesgar, pasar turno |

## Diseño (UML)

Los diagramas están en `docs/uml/` (se regeneran con `python docs/make_uml.py`):

1. `01_casos_de_uso.png` · 2. `02_clases.png` · 3. `03_entidad_relacion.png` · 4. `04_secuencia_adivinar.png` · 5. `05_secuencia_duelo.png` · 6. `06_arquitectura.png`

![Clases](docs/uml/02_clases.png)
![ER](docs/uml/03_entidad_relacion.png)

## Decisiones de diseño

- **La respuesta no se filtra:** en los juegos y en los duelos el servidor es la única fuente de verdad; el cliente recibe solo las pistas que corresponden al intento actual y el agente secreto propio recién se revela al terminar.
- **Sin WebSockets:** el duelo usa *polling* cada 2 s, suficiente para un juego por turnos y más simple de desplegar.
- **XSS:** todo texto ingresado por usuarios se inserta con `textContent`, nunca con `innerHTML`.
- **Consultas parametrizadas** en todo el acceso a SQLite.
- **Sin cuentas de usuario:** el duelo usa un token aleatorio por jugador y sala.

## Limitaciones conocidas

- Las imágenes se cargan desde la CDN de valorant-api.com (requiere internet).
- Sin autenticación: el ranking se basa en el nombre que escribe cada jugador.
- Servidor de desarrollo de Flask: para producción usar un WSGI (por ejemplo `gunicorn run:app`) detrás de HTTPS.

## Herramientas de IA utilizadas

Se utilizó **Claude (Anthropic) mediante Claude Code** como asistente de desarrollo: generación y revisión de código, diagramas y borradores de documentación. El diseño, las decisiones y la validación final fueron revisadas por el autor.
