"""Genera la ficha técnica (.docx) y la presentación (.pptx) en entregables/.
Antes: python docs/make_uml.py   Uso: python scripts/build_docs.py"""
import os

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from pptx import Presentation
from pptx.dml.color import RGBColor as PRGB
from pptx.util import Emu, Inches as PIn, Pt as PPt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UML = os.path.join(ROOT, "docs", "uml")
OUT = os.path.join(ROOT, "entregables")
os.makedirs(OUT, exist_ok=True)
TITLE = "ValoPlay: plataforma web de juegos y herramientas para jugadores de Valorant"
SHOT = os.path.join(ROOT, "docs", "capturas")


# ===================================================================== FICHA TÉCNICA
def ficha():
    d = Document()
    d.styles["Normal"].font.name = "Calibri"
    d.styles["Normal"].font.size = Pt(11)
    d.add_heading("Ficha técnica — Proyecto final", 0)
    d.add_paragraph("Alumno/a: ____________________    Legajo: ________    Fecha: ________")

    d.add_heading("1. Título", 1)
    d.add_paragraph(TITLE)

    d.add_heading("2. Objetivo", 1)
    d.add_paragraph("Desarrollar una aplicación web full stack, accesible desde el navegador y sin hardware especializado, que "
                    "ofrezca a grupos de amigos y comunidades de Valorant una ruleta de agentes con desafíos, un creador de kill feed, "
                    "juegos de adivinar (agente, habilidad, arma y skin) y duelos 1 vs 1 por código de sala.")
    d.add_paragraph("Objetivos específicos:")
    for t in ["Diseñar el sistema con UML (casos de uso, clases, entidad-relación, secuencia y arquitectura).",
              "Implementar una API REST en Python (Flask) con base de datos relacional SQLite.",
              "Construir una interfaz gráfica con HTML, CSS y JavaScript.",
              "Verificar el producto con pruebas automatizadas y manuales documentadas.",
              "Documentar instalación y uso, y presentarlo como producto con propuesta comercial."]:
        d.add_paragraph(t, style="List Bullet")

    d.add_heading("3. Alcance", 1)
    d.add_paragraph("Incluye (tipo de desarrollo: full stack):", style=None)
    for t in ["Ruleta: nombres y agentes elegibles o aleatorios, filtro por rol, desafíos base y propios, historial.",
              "Adivina: 4 modos con pistas progresivas, puntaje y ranking por modo.",
              "Kill feed: editor con vista previa, guardado, galería y exportación a video .mov.",
              "Duelo 1v1: salas por código, agente visible solo para el rival, chat por turnos.",
              "Catálogo (30 agentes, 21 armas, 1438 skins) obtenido de valorant-api.com y guardado localmente."]:
        d.add_paragraph(t, style="List Bullet")
    d.add_paragraph("No incluye: cuentas de usuario/autenticación, pagos, aplicación móvil nativa ni WebSockets (el duelo usa polling).")

    d.add_heading("4. Fundamentación", 1)
    d.add_paragraph("Valorant es un juego con una comunidad muy activa que juega en grupo y consume contenido. Las dinámicas "
                    "para variar las partidas (retos, sorteos de agentes) y la generación de contenido (kill feeds para clips) "
                    "se resuelven hoy con herramientas dispersas o manuales. ValoPlay las reúne en una sola web gratuita y sin registro. "
                    "El proyecto permite aplicar de forma integrada lo visto en la tecnicatura: programación orientada a objetos, "
                    "bases de datos relacionales, ingeniería de software con modelado UML, desarrollo web y testing.")

    d.add_heading("5. Plan de trabajo (metodología incremental)", 1)
    t = d.add_table(rows=1, cols=3); t.style = "Light Grid Accent 1"
    for i, x in enumerate(["Iteración", "Actividades", "Entregable"]): t.rows[0].cells[i].text = x
    plan = [("1. Análisis y diseño", "Relevamiento, casos de uso, modelo de datos, arquitectura", "Diagramas UML"),
            ("2. Datos", "Esquema SQLite, carga del catálogo", "schema.sql + snapshot"),
            ("3. Backend I", "Ruleta y desafíos", "API + pruebas"),
            ("4. Backend II", "Juegos de adivinar y ranking", "API + pruebas"),
            ("5. Backend III", "Kill feed y duelo 1v1", "API + pruebas"),
            ("6. Frontend", "SPA HTML/CSS/JS, 5 pantallas", "Interfaz funcional"),
            ("7. Pruebas y documentación", "Plan de pruebas, README, manual", "Informe de pruebas"),
            ("8. Entrega", "Video demo, presentación, demo en vivo, despliegue", "Producto final")]
    for r in plan:
        c = t.add_row().cells
        for i, x in enumerate(r): c[i].text = x
    d.add_paragraph("Las fechas de cada iteración se registran en la bitácora (docs/bitacora.md).")

    d.add_heading("6. Herramientas y tecnologías", 1)
    for x in ["Lenguajes: Python 3, JavaScript, HTML5, CSS3, SQL.",
              "Framework: Flask. Base de datos: SQLite. Pruebas: pytest.",
              "Entorno: Visual Studio Code / Claude Code, Git y GitHub.",
              "IA utilizada: Claude (Anthropic) mediante Claude Code, como asistente de desarrollo (ver IA_USO.md)."]:
        d.add_paragraph(x, style="List Bullet")

    d.add_heading("7. Materias relacionadas", 1)
    d.add_paragraph("(Ajustar a los nombres exactos del plan de estudios.)")
    for x in ["Programación (paradigma orientado a objetos y funcional)", "Bases de datos (modelo ER, SQL)",
              "Ingeniería / Análisis y diseño de sistemas (UML, metodologías)", "Desarrollo web (HTML, CSS, JavaScript, API REST)",
              "Testing y calidad de software"]:
        d.add_paragraph(x, style="List Bullet")

    d.add_heading("8. Bibliografía", 1)
    for x in ["Sommerville, I. Ingeniería de Software. Pearson.",
              "Fowler, M. UML Distilled: A Brief Guide to the Standard Object Modeling Language. Addison-Wesley.",
              "Elmasri, R. y Navathe, S. Fundamentos de Sistemas de Bases de Datos. Pearson.",
              "Grinberg, M. Flask Web Development. O'Reilly.",
              "Documentación oficial de Flask (flask.palletsprojects.com), SQLite (sqlite.org), pytest (docs.pytest.org) y MDN Web Docs (developer.mozilla.org).",
              "valorant-api.com — API comunitaria no oficial de datos de Valorant."]:
        d.add_paragraph(x, style="List Bullet")
    d.add_paragraph("Aviso: proyecto educativo no afiliado a Riot Games, Inc. VALORANT es marca de Riot Games.")
    path = os.path.join(OUT, "Ficha_tecnica_ValoPlay.docx")
    d.save(path); return path


# ===================================================================== PRESENTACIÓN
BG, RED, CREAM, MUTED = PRGB(0x0F, 0x19, 0x23), PRGB(0xFF, 0x46, 0x55), PRGB(0xEC, 0xE8, 0xE1), PRGB(0x8D, 0x9A, 0xA8)


def deck():
    p = Presentation(); p.slide_width, p.slide_height = PIn(13.333), PIn(7.5)
    blank = p.slide_layouts[6]

    def slide(title, section=None):
        s = p.slides.add_slide(blank)
        s.background.fill.solid(); s.background.fill.fore_color.rgb = BG
        bar = s.shapes.add_shape(1, 0, 0, PIn(0.18), p.slide_height); bar.fill.solid(); bar.fill.fore_color.rgb = RED; bar.line.fill.background()
        if section:
            text(s, section.upper(), 0.6, 0.3, 8, 0.4, 12, MUTED, True)
        text(s, title, 0.6, 0.65, 12, 0.9, 32, CREAM, True)
        return s

    def text(s, t, x, y, w, h, size=18, color=CREAM, bold=False):
        tb = s.shapes.add_textbox(PIn(x), PIn(y), PIn(w), PIn(h)); tf = tb.text_frame; tf.word_wrap = True
        r = tf.paragraphs[0].add_run(); r.text = t; r.font.size = PPt(size); r.font.color.rgb = color; r.font.bold = bold
        return tf

    def bullets(s, items, x=0.6, y=1.8, w=12, size=20):
        tf = text(s, items[0], x, y, w, 5, size)
        for it in items[1:]:
            para = tf.add_paragraph(); para.space_before = PPt(10)
            r = para.add_run(); r.text = it; r.font.size = PPt(size); r.font.color.rgb = CREAM
        for para in tf.paragraphs:
            if not para.runs[0].text.startswith("•"): para.runs[0].text = "•  " + para.runs[0].text

    def picture(s, name, max_w=12.2, max_h=5.5, y=1.6):
        from PIL import Image
        path = os.path.join(UML, name)
        w, h = Image.open(path).size; ratio = min(max_w / (w / 130), max_h / (h / 130), 9)
        iw, ih = w / 130 * ratio, h / 130 * ratio
        bgp = s.shapes.add_shape(1, PIn((13.333 - iw) / 2 - 0.05), PIn(y - 0.05), PIn(iw + 0.1), PIn(ih + 0.1)); bgp.fill.solid(); bgp.fill.fore_color.rgb = PRGB(255, 255, 255); bgp.line.fill.background()
        s.shapes.add_picture(path, PIn((13.333 - iw) / 2), PIn(y), PIn(iw), PIn(ih))

    # --- portada
    s = slide("ValoPlay"); text(s, "Juegos y herramientas para jugadores de Valorant", 0.6, 1.7, 12, 0.8, 24, RED, True)
    text(s, "Proyecto final · Tecnicatura en Programación\nAlumno/a: ______________   Docente: ______________", 0.6, 3.0, 12, 1.2, 18, MUTED)

    # --- comercial
    slide("El problema", "Parte comercial") and None
    s = p.slides[-1]; bullets(s, ["Los grupos de amigos se aburren de las mismas partidas.", "Las dinámicas (retos, sorteos de agentes) usan ruletas genéricas, sin contenido de Valorant.",
                                   "Armar un kill feed para un clip es un trabajo manual en editores de imagen.", "Los quizzes de Valorant están dispersos y no tienen ranking ni duelos."])
    s = slide("La solución", "Parte comercial"); bullets(s, ["Una web gratuita, sin instalación ni registro.", "🎰 Ruleta de agentes con desafíos, eligiendo tu nombre y agente.",
                                                           "🧠 Adivina el agente, la habilidad, el arma o la skin, con pistas y ranking.", "💀 Creador de kill feed que se exporta como video .mov.", "🎯 Aim trainer de 30 segundos con puntaje y ranking.", "⚔️ Duelo 1 vs 1: cada uno ve el agente del rival y adivina el suyo."])
    s = slide("Público y propuesta de valor", "Parte comercial"); bullets(s, ["Squads de amigos (16–30 años) · streamers · comunidades de Discord.",
                                                                             "Datos siempre al día: 30 agentes, 21 armas, 1438 skins desde valorant-api.com.", "Diversión inmediata y contenido compartible.", "Hipótesis de ingresos: publicidad discreta y versión 'comunidad' con salas privadas."])
    s = slide("Demo del producto", "Parte comercial"); bullets(s, ["Ruleta → Adivina → Kill feed (.mov) → Aim trainer → Duelo 1v1", "Video pregrabado + demostración en vivo el día del final."])
    # capturas opcionales
    if os.path.isdir(SHOT):
        for f in sorted(os.listdir(SHOT)):
            if f.lower().endswith((".png", ".jpg")):
                s = slide(os.path.splitext(f)[0].replace("_", " ").title(), "Capturas")
                from PIL import Image
                w, h = Image.open(os.path.join(SHOT, f)).size; sc = min(12.2 / w, 5.4 / h)
                s.shapes.add_picture(os.path.join(SHOT, f), PIn((13.333 - w * sc) / 2), PIn(1.6), PIn(w * sc), PIn(h * sc))

    # --- técnica
    s = slide("Stack y herramientas", "Parte técnica"); bullets(s, ["Backend: Python 3 + Flask (API REST), POO y servicios.", "Base de datos: SQLite, 14 tablas con claves foráneas e índices.",
                                                                     "Frontend: HTML5 + CSS3 + JavaScript (SPA sin frameworks).", "Video: ffmpeg (imageio-ffmpeg) convierte la grabación del navegador a .mov.", "Pruebas: pytest (38 casos) + pruebas manuales.", "Entorno: VS Code / Claude Code · Git y GitHub.",
                                                                     "IA: Claude (Anthropic) como asistente de desarrollo, declarado en IA_USO.md."])
    s = slide("Bitácora de avance (incremental)", "Parte técnica")
    bullets(s, ["1 Análisis y diseño → UML", "2 Base de datos y catálogo (1438 skins)", "3-5 Backend: ruleta, juegos, kill feed, duelo", "6 Frontend: SPA con 5 pantallas",
                "7 Pruebas (38/38) y documentación", "8 Entrega: video, demo en vivo, nube"], size=19)
    for title, f in [("Casos de uso", "01_casos_de_uso.png"), ("Diagrama de clases", "02_clases.png"), ("Modelo entidad-relación", "03_entidad_relacion.png"),
                     ("Secuencia: adivinar", "04_secuencia_adivinar.png"), ("Secuencia: duelo 1v1", "05_secuencia_duelo.png"), ("Arquitectura", "06_arquitectura.png")]:
        s = slide(title, "UML"); picture(s, f, y=1.55, max_h=5.6)
    s = slide("Pruebas", "Parte técnica"); bullets(s, ["38 pruebas automatizadas: 38 aprobadas, 0 fallidas.", "Cubren catálogo, ruleta, 4 modos de juego, kill feed, exportación a .mov, aim trainer y duelo.",
                                                       "Verificación manual en navegador sin errores de consola.", "5 defectos hallados y corregidos (docs/PRUEBAS.md)."])
    s = slide("Decisiones de diseño", "Parte técnica"); bullets(s, ["La respuesta correcta nunca llega al navegador mientras se juega.", "El agente propio en el duelo se revela solo al terminar.",
                                                                  "Duelo por polling (2 s): simple y fácil de desplegar.", "Texto de usuarios con textContent (anti-XSS) y consultas SQL parametrizadas."])
    s = slide("Próximos pasos", "Cierre"); bullets(s, ["Despliegue en la nube con dominio propio.", "Cuentas y ranking global.", "WebSockets y modo equipos.", "Repositorio: github.com/<usuario>/valoplay"])
    path = os.path.join(OUT, "Presentacion_ValoPlay.pptx"); p.save(path); return path


if __name__ == "__main__":
    print(ficha()); print(deck())
