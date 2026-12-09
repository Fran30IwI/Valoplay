"""Genera la Ficha de propuesta de Prácticas de Laboratorio (formato de la cátedra).

Uso: python scripts/build_propuesta.py
Salida: entregables/Propuesta_Practicas_ValoPlay.docx
Los campos entre [corchetes] los completa el alumno.
"""
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

OUT = Path(__file__).resolve().parent.parent / "entregables" / "Propuesta_Practicas_ValoPlay.docx"

doc = Document()
doc.styles["Normal"].font.name = "Arial"
doc.styles["Normal"].font.size = Pt(10.5)

p = doc.add_paragraph()
p.add_run("Tecnicatura en Programación de Computadoras (560)").bold = True
doc.add_paragraph("Prácticas de laboratorio")
t = doc.add_heading("Ficha de propuesta de Prácticas de Laboratorio", level=1)
t.alignment = WD_ALIGN_PARAGRAPH.LEFT


def table(rows, header=True):
    tb = doc.add_table(rows=len(rows), cols=len(rows[0]))
    tb.style = "Table Grid"
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = tb.cell(i, j)
            cell.text = val
            if header and i == 0:
                for r in cell.paragraphs[0].runs:
                    r.bold = True
    doc.add_paragraph()
    return tb


doc.add_heading("Alumnos del Equipo", level=2)
table([["Apellido", "Nombre", "Matrícula", "Celular"],
       ["[Apellido]", "[Nombre]", "[Matrícula]", "[Celular]"]])

doc.add_heading("Datos Generales", level=2)
table([["Año", "2026"],
       ["Fecha de Presentación", "[dd/mm/aaaa]"],
       ["Docente Tutor", "[Nombre del docente tutor]"]], header=False)

doc.add_heading("Título del Trabajo Propuesto", level=2)
doc.add_paragraph("ValoPlay: aplicación web de minijuegos y herramientas para la comunidad de "
                  "Valorant (ruleta de agentes con desafíos, juegos de adivinanza, creador de "
                  "kill feed con exportación a video, aim trainer y duelo 1 contra 1)")

doc.add_heading("Objetivo del Trabajo", level=2)
doc.add_paragraph("Creación de un producto de software funcional, presentado como producto "
                  "comercial, que ofrezca a jugadores de Valorant un conjunto de juegos y "
                  "herramientas en una interfaz web, con persistencia de datos en una base de "
                  "datos y documentación técnica (UML, pruebas, guía de instalación y uso).")

doc.add_heading("Alcance", level=2)
doc.add_paragraph("El alcance planteado consiste en desarrollar una aplicación con los "
                  "siguientes componentes y características:")
for s in [
    "Ruleta de agentes con desafíos: el jugador elige su nombre y agente (o sortea) y los "
    "del rival; incluye desafíos propios que se pueden crear y borrar.",
    "Cuatro juegos de adivinanza (agente, habilidad, arma y skin) con pistas progresivas, "
    "puntaje y ranking; la respuesta correcta se valida siempre en el servidor.",
    "Creador de kill feed con galería de feeds guardados y exportación a video .mov.",
    "Aim trainer de 30 segundos con tres dificultades; el servidor calcula el puntaje y "
    "mantiene un ranking por dificultad.",
    "Duelo 1 contra 1 \"adivina el agente del otro\" con sala por código, turnos y chat.",
    "Base de datos relacional SQLite (14 tablas) y catálogo de agentes, armas y skins "
    "obtenido de la API pública valorant-api.com.",
    "Interfaz web (HTML, CSS y JavaScript) y servidor en Python con Flask.",
    "Documentación: diagramas UML, plan de pruebas (38 casos automatizados), manual de "
    "usuario, bitácora y declaración de uso de IA.",
    "Despliegue: [local / en la nube mediante un VPS de Hostinger — completar].",
    "Está fuera de alcance el desarrollo de un módulo de autenticación de usuarios con "
    "cuenta y contraseña (los jugadores se identifican con un apodo) y cualquier "
    "integración con el cliente oficial del juego.",
]:
    doc.add_paragraph(s, style="List Bullet")

doc.add_heading("Fundamentación", level=2)
for s in [
    "Valorant es un videojuego competitivo con una comunidad muy activa que consume contenido "
    "y herramientas complementarias: sorteos de agentes para jugar con amigos, desafíos, "
    "trivias y entrenadores de puntería. Hoy esas utilidades están dispersas y muchas "
    "requieren registro o están en inglés. ValoPlay las reúne en una sola aplicación gratuita, "
    "en español y sin instalación.",
    "Desarrollar este producto permite aplicar de forma integrada lo visto en la tecnicatura: "
    "programación orientada a objetos y por capas (rutas, servicios, modelos), diseño de base "
    "de datos relacional, consumo de una API REST externa, interfaces web, pruebas "
    "automatizadas, modelado UML y despliegue en un servidor.",
    "Aparecen además problemas técnicos concretos: evitar que el cliente conozca la respuesta "
    "de un juego, validar en el servidor los resultados del aim trainer para limitar trampas, "
    "sincronizar dos jugadores en un duelo mediante consultas periódicas y convertir un video "
    "grabado en el navegador a formato .mov.",
    "El trabajo se organiza como un producto real, con una parte comercial (propuesta de valor, "
    "público objetivo, landing page y video de presentación) y una parte técnica (arquitectura, "
    "UML, pruebas y bitácora). Se usó una herramienta de IA (Claude) como asistente de "
    "desarrollo, declarada en el archivo IA_USO.md del repositorio.",
]:
    doc.add_paragraph(s)

doc.add_heading("Plan de Trabajo", level=2)
meses = ["[MES 1]", "[MES 2]", "[MES 3]", "[MES 4]"]
acts = [
    ("Relevamiento, análisis y caso de negocio", "X   "),
    ("Diseño: UML y modelo de datos", "XX  "),
    ("Desarrollo del servidor, base de datos y catálogo", " XX "),
    ("Desarrollo de la interfaz y de los juegos", " XX "),
    ("Aim trainer y exportación de video", "  X "),
    ("Pruebas y evaluación de resultados", "  XX"),
    ("Despliegue y landing page", "   X"),
    ("Documentación formal, video y presentación", "XXXX"),
]
table([["Actividad"] + meses] + [[a] + ["X" if c == "X" else "" for c in marks] for a, marks in acts])

doc.add_heading("Asignaturas con las cuales se Relaciona la Propuesta", level=2)
table([["Programación I", ""], ["Programación II", ""], ["Programación III", "X"],
       ["Programación en Base de Datos", "X"], ["Programación en Ambiente de Redes", "X"],
       ["Proyecto de Construcción de Software", "X"]], header=False)

doc.add_heading("Bibliografía y Otras Referencias", level=2)
for s in [
    "[1] valorant-api.com, API comunitaria no oficial de datos de Valorant - https://valorant-api.com",
    "[2] Flask Documentation - https://flask.palletsprojects.com",
    "[3] SQLite Documentation - https://www.sqlite.org/docs.html",
    "[4] MDN Web Docs: Canvas API y MediaRecorder - https://developer.mozilla.org",
    "[5] FFmpeg Documentation - https://ffmpeg.org/documentation.html",
]:
    doc.add_paragraph(s)

doc.add_heading("Aprobación de la Propuesta", level=2)
table([["Fecha", "A completar por el docente tutor"],
       ["Resultado", "A completar por el docente tutor"],
       ["Observaciones", "A completar por el docente tutor"]], header=False)

OUT.parent.mkdir(exist_ok=True)
doc.save(OUT)
print("Generado:", OUT)
