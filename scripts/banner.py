"""Genera el encabezado animado (SVG) del perfil segun el efecto del tema.

Los SVG usan animaciones CSS, que GitHub muestra dentro de una etiqueta <img>.
"""
import math
import random
from xml.sax.saxutils import escape

W, H = 1200, 280
FUENTE = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"


def _fondo(c1, c2, c3):
    return f"""<defs>
  <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#{c1}"/><stop offset=".55" stop-color="#{c2}"/><stop offset="1" stop-color="#{c3}"/>
  </linearGradient>
  <radialGradient id="brillo" cx=".5" cy=".45" r=".6">
    <stop offset="0" stop-color="#fff" stop-opacity=".18"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="marco"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<rect width="{W}" height="{H}" rx="18" fill="url(#g)"/>
<rect width="{W}" height="{H}" rx="18" fill="url(#brillo)"/>"""


def _texto(nombre, subtitulo, color_sub, tercera=""):
    ancho = min(len(subtitulo) * 12.5 + 48, W - 80)
    y = H / 2 + 34
    extra = (f'<text x="{W/2}" y="{y + 46}" font-size="17" fill="#ffffffd9" class="aparece d3" letter-spacing="2">{escape(tercera)}</text>'
             if tercera else "")
    return f"""<g font-family="{FUENTE}" text-anchor="middle">
  <text x="{W/2}" y="{H/2 - 14}" font-size="58" font-weight="700" fill="#fff" class="aparece" style="paint-order:stroke" stroke="#00000040" stroke-width="6">{escape(nombre)}</text>
  <rect x="{W/2 - ancho/2:.0f}" y="{y - 26}" width="{ancho:.0f}" height="38" rx="19" fill="#000" fill-opacity=".38" class="aparece d2"/>
  <text x="{W/2}" y="{y}" font-size="22" font-weight="600" fill="#{color_sub}" class="aparece d2" letter-spacing=".5">{escape(subtitulo)}</text>
  {extra}
</g>"""


ESTILO_BASE = """
.aparece{opacity:0;animation:ap 1.2s ease-out forwards}.d2{animation-delay:.5s}.d3{animation-delay:.9s}
@keyframes ap{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
@keyframes cae{from{transform:translateY(-30px)}to{transform:translateY(320px)}}
@keyframes vaiven{0%,100%{transform:translateX(-8px)}50%{transform:translateX(8px)}}
@keyframes titila{0%,100%{opacity:1}50%{opacity:.25}}
@keyframes sube{from{transform:translateY(40px);opacity:0}15%{opacity:1}to{transform:translateY(-320px);opacity:0}}
@keyframes gira{to{transform:rotate(360deg)}}
@keyframes vuela{from{transform:translateX(-120px)}to{transform:translateX(1320px)}}
@keyframes aletea{0%,100%{transform:scaleY(1)}50%{transform:scaleY(.4)}}
@keyframes pulso{0%,100%{opacity:.25;r:3}50%{opacity:1;r:6}}
@keyframes traza{from{stroke-dashoffset:1400}to{stroke-dashoffset:0}}
@keyframes estalla{0%{transform:scale(0);opacity:0}10%{opacity:1}70%{opacity:1}100%{transform:scale(1);opacity:0}}
"""


# ---------------------------------------------------------------- efectos ----

def nieve(rnd, colores):
    capas = []
    # luces navidenas colgando arriba
    puntos = []
    for i in range(0, W + 40, 40):
        puntos.append((i, 18 + 14 * math.sin(i / 70)))
    camino = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in puntos)
    capas.append(f'<path d="{camino}" stroke="#1b1b1b" stroke-width="2" fill="none" opacity=".7"/>')
    tonos = ["FF3B3B", "FFD54F", "4CAF50", "40C4FF", "FF80AB"]
    for k, (x, y) in enumerate(puntos[1:-1]):
        c = tonos[k % len(tonos)]
        capas.append(f'<ellipse cx="{x}" cy="{y+9}" rx="5" ry="8" fill="#{c}" filter="url(#glow)" style="animation:titila {1+(k%3)*.4:.1f}s {k*.15:.2f}s infinite"/>')
    # arboles a los lados
    def arbol(x, base, alto, delay):
        a = alto
        return (f'<g><polygon points="{x},{base-a} {x-a*.42},{base-a*.38} {x+a*.42},{base-a*.38}" fill="#0b4d1f"/>'
                f'<polygon points="{x},{base-a*.72} {x-a*.5},{base} {x+a*.5},{base}" fill="#0e6b2b"/>'
                f'<polygon points="{x},{base-a-14} {x+5},{base-a-4} {x+15},{base-a-4} {x+7},{base-a+3} {x+10},{base-a+13} {x},{base-a+7} {x-10},{base-a+13} {x-7},{base-a+3} {x-15},{base-a-4} {x-5},{base-a-4}" fill="#FFD700" filter="url(#glow)" style="animation:titila 1.6s {delay}s infinite"/>'
                + "".join(f'<circle cx="{x + rnd.uniform(-a*.35, a*.35):.0f}" cy="{base - rnd.uniform(a*.1, a*.6):.0f}" r="3.5" fill="#{rnd.choice(tonos)}" style="animation:titila {rnd.uniform(.8,1.8):.1f}s {rnd.uniform(0,1):.1f}s infinite"/>' for _ in range(7))
                + "</g>")
    capas += [arbol(90, 265, 150, 0), arbol(185, 268, 105, .5), arbol(1110, 265, 150, .3), arbol(1015, 268, 105, .8)]
    # suelo nevado
    capas.append(f'<path d="M0,{H-22} Q200,{H-40} 400,{H-24} T800,{H-26} T1200,{H-30} V{H} H0Z" fill="#fff" opacity=".92"/>')
    # copos
    for _ in range(90):
        x, r = rnd.uniform(0, W), rnd.uniform(1.2, 4.2)
        dur, delay = rnd.uniform(6, 14), -rnd.uniform(0, 14)
        capas.append(f'<g style="animation:vaiven {rnd.uniform(2,5):.1f}s ease-in-out infinite"><circle cx="{x:.0f}" cy="0" r="{r:.1f}" fill="#fff" opacity="{rnd.uniform(.5,1):.2f}" style="animation:cae {dur:.1f}s linear {delay:.1f}s infinite"/></g>')
    return capas


def fuegos(rnd, colores):
    capas = []
    paleta = ["FFD700", "FF5252", "40C4FF", "B388FF", "69F0AE", "FFFFFF"]
    for b in range(9):
        cx, cy = rnd.uniform(80, W - 80), rnd.uniform(40, 150)
        if 330 < cx < 870 and cy > 90:
            cy = rnd.uniform(35, 70)
        c, dur, delay = rnd.choice(paleta), rnd.uniform(2.2, 3.4), rnd.uniform(0, 3)
        rayos = "".join(
            f'<line x1="0" y1="0" x2="{math.cos(a)*60:.0f}" y2="{math.sin(a)*60:.0f}" stroke="#{c}" stroke-width="2.5" stroke-linecap="round"/>'
            f'<circle cx="{math.cos(a)*66:.0f}" cy="{math.sin(a)*66:.0f}" r="3" fill="#{c}"/>'
            for a in [i * math.pi / 8 for i in range(16)])
        capas.append(f'<g transform="translate({cx:.0f},{cy:.0f})"><g filter="url(#glow)" style="transform-origin:0 0;animation:estalla {dur:.1f}s ease-out {delay:.1f}s infinite;opacity:0">{rayos}</g></g>')
    for _ in range(40):
        capas.append(f'<circle cx="{rnd.uniform(0,W):.0f}" cy="{rnd.uniform(0,H):.0f}" r="{rnd.uniform(.6,1.6):.1f}" fill="#fff" style="animation:titila {rnd.uniform(1,3):.1f}s {rnd.uniform(0,2):.1f}s infinite"/>')
    return capas


def confeti(rnd, colores):
    capas = []
    paleta = list(colores) + ["FFFFFF", "FFD700"]
    for _ in range(110):
        x, w, h = rnd.uniform(0, W), rnd.uniform(5, 10), rnd.uniform(9, 16)
        c, dur, delay = rnd.choice(paleta), rnd.uniform(4, 9), -rnd.uniform(0, 9)
        capas.append(
            f'<g style="animation:cae {dur:.1f}s linear {delay:.1f}s infinite"><g transform="translate({x:.0f},0)">'
            f'<rect x="{-w/2:.1f}" y="{-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="1.5" fill="#{c}" style="transform-box:fill-box;transform-origin:center;animation:gira {rnd.uniform(1,3):.1f}s linear infinite"/></g></g>')
    return capas


def corazones(rnd, colores):
    capas = []
    for _ in range(40):
        x, s = rnd.uniform(20, W - 20), rnd.uniform(.5, 1.4)
        dur, delay = rnd.uniform(6, 11), -rnd.uniform(0, 11)
        c = rnd.choice(["FF4081", "FF80AB", "FFFFFF", "F50057"])
        capas.append(
            f'<g style="animation:sube {dur:.1f}s ease-in {delay:.1f}s infinite"><g transform="translate({x:.0f},{H}) scale({s:.2f})">'
            f'<path d="M0,6 C-10,-6 -22,4 0,20 C22,4 10,-6 0,6Z" fill="#{c}" opacity=".85"/></g></g>')
    return capas


def murcielagos(rnd, colores):
    capas = [f'<circle cx="1030" cy="80" r="52" fill="#FFF3C4" filter="url(#glow)" opacity=".95"/>',
             f'<circle cx="1050" cy="70" r="46" fill="#{colores[0]}" opacity=".25"/>']
    for i in range(9):
        y, s = rnd.uniform(30, 200), rnd.uniform(.6, 1.2)
        dur, delay = rnd.uniform(7, 13), -rnd.uniform(0, 13)
        capas.append(
            f'<g style="animation:vuela {dur:.1f}s linear {delay:.1f}s infinite"><g transform="translate(0,{y:.0f}) scale({s:.2f})">'
            f'<path d="M0,0 C-8,-10 -20,-10 -30,-2 C-22,-2 -18,4 -14,8 C-10,2 -4,2 0,6 C4,2 10,2 14,8 C18,4 22,-2 30,-2 C20,-10 8,-10 0,0Z" fill="#111" '
            f'style="transform-box:fill-box;transform-origin:center;animation:aletea .35s ease-in-out infinite"/></g></g>')
    for k in range(5):
        x = 60 + k * 230
        capas.append(f'<g transform="translate({x},{H-30})"><ellipse rx="24" ry="20" fill="#FF7A00"/><path d="M-2,-20 q2,-10 8,-12" stroke="#2E7D32" stroke-width="4" fill="none"/>'
                     f'<polygon points="-10,-5 -4,-5 -7,-11" fill="#FFE082" style="animation:titila 1.2s {k*.3:.1f}s infinite"/><polygon points="4,-5 10,-5 7,-11" fill="#FFE082" style="animation:titila 1.2s {k*.3:.1f}s infinite"/>'
                     f'<path d="M-10,4 q10,8 20,0" stroke="#FFE082" stroke-width="3" fill="none"/></g>')
    return capas


def luces(rnd, colores):
    capas = []
    for _ in range(45):
        x, r = rnd.uniform(0, W), rnd.uniform(2, 5)
        dur, delay = rnd.uniform(7, 13), -rnd.uniform(0, 13)
        capas.append(f'<g style="animation:sube {dur:.1f}s ease-in {delay:.1f}s infinite"><circle cx="{x:.0f}" cy="{H}" r="{r:.1f}" fill="#FFC107" filter="url(#glow)"/></g>')
    for k in range(9):
        x = 90 + k * 128
        capas.append(f'<g transform="translate({x},{H-12})"><rect x="-6" y="-46" width="12" height="46" rx="2" fill="#FFF8E1"/>'
                     f'<path d="M0,-74 C8,-62 7,-52 0,-48 C-7,-52 -8,-62 0,-74Z" fill="#FFB300" filter="url(#glow)" style="transform-box:fill-box;transform-origin:bottom;animation:titila {rnd.uniform(.6,1.2):.1f}s infinite"/></g>')
    return capas


def datos(rnd, colores):
    capas = []
    nodos = [(rnd.uniform(20, W - 20), rnd.uniform(20, H - 20)) for _ in range(34)]
    for i, (x1, y1) in enumerate(nodos):
        for x2, y2 in nodos[i + 1:]:
            if math.hypot(x1 - x2, y1 - y2) < 170:
                capas.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="#fff" stroke-opacity=".12"/>')
    for x, y in nodos:
        capas.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="3" fill="#{colores[2] if len(colores) > 2 else "fff"}" style="animation:pulso {rnd.uniform(2,4):.1f}s {rnd.uniform(0,3):.1f}s infinite"/>')
    serie = [(x, H - 40 - 50 * math.sin(x / 140) - 25 * math.sin(x / 47) - rnd.uniform(0, 12)) for x in range(0, W + 1, 30)]
    d = "M" + " L".join(f"{x},{y:.0f}" for x, y in serie)
    capas.append(f'<path d="{d}" fill="none" stroke="#7fd3ea" stroke-width="3" stroke-dasharray="1400" stroke-linecap="round" opacity=".55" style="animation:traza 6s ease-in-out infinite alternate"/>')
    return capas


EFECTOS = {"nieve": nieve, "fuegos": fuegos, "confeti": confeti, "corazones": corazones,
           "murcielagos": murcielagos, "luces": luces, "datos": datos}


def generar_svg(efecto, colores, nombre, subtitulo, color_sub, semilla, tercera=""):
    rnd = random.Random(semilla)
    capas = EFECTOS.get(efecto, datos)(rnd, colores)
    fondo_capas = [c for c in capas]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(nombre)}">'
            f"<style>{ESTILO_BASE}</style>{_fondo(*colores)}"
            f'<g clip-path="url(#marco)">{"".join(fondo_capas)}</g>'
            f"{_texto(nombre, subtitulo, color_sub, tercera)}</svg>")


# ------------------------------------------------------ separadores --------
SH = 90


def generar_separador(efecto, colores, semilla):
    """Franja transparente con la animacion del tema, para poner entre secciones.

    Los colores se eligen para verse en modo claro y oscuro de GitHub.
    """
    rnd = random.Random(semilla)
    est = """@keyframes cae{from{transform:translateY(-15px)}to{transform:translateY(105px)}}
@keyframes sube{from{transform:translateY(20px);opacity:0}20%{opacity:1}to{transform:translateY(-110px);opacity:0}}
@keyframes vaiven{0%,100%{transform:translateX(-6px)}50%{transform:translateX(6px)}}
@keyframes gira{to{transform:rotate(360deg)}}
@keyframes titila{0%,100%{opacity:1}50%{opacity:.15}}
@keyframes vuela{from{transform:translateX(-60px)}to{transform:translateX(1260px)}}"""
    c = []
    if efecto == "nieve":
        for _ in range(70):
            x, r = rnd.uniform(0, W), rnd.uniform(1.5, 4)
            col = rnd.choice(["#9fc3df", "#c3d9ea", "#ffffff", "#7fb0d6"])
            c.append(f'<g style="animation:vaiven {rnd.uniform(2,4):.1f}s ease-in-out infinite"><circle cx="{x:.0f}" cy="0" r="{r:.1f}" fill="{col}" stroke="#7fa7c9" stroke-opacity=".5" stroke-width=".6" '
                     f'style="animation:cae {rnd.uniform(4,8):.1f}s linear {-rnd.uniform(0,8):.1f}s infinite"/></g>')
    elif efecto == "confeti":
        for _ in range(60):
            col = rnd.choice(list(colores) + ["FFD700", "E91E63", "29B6F6"])
            c.append(f'<g style="animation:cae {rnd.uniform(3,6):.1f}s linear {-rnd.uniform(0,6):.1f}s infinite"><g transform="translate({rnd.uniform(0,W):.0f},0)">'
                     f'<rect x="-4" y="-6" width="8" height="12" rx="1.5" fill="#{col}" style="transform-box:fill-box;transform-origin:center;animation:gira {rnd.uniform(1,2.5):.1f}s linear infinite"/></g></g>')
    elif efecto == "corazones":
        for _ in range(28):
            c.append(f'<g style="animation:sube {rnd.uniform(4,7):.1f}s ease-in {-rnd.uniform(0,7):.1f}s infinite"><g transform="translate({rnd.uniform(10,W-10):.0f},{SH}) scale({rnd.uniform(.4,.9):.2f})">'
                     f'<path d="M0,6 C-10,-6 -22,4 0,20 C22,4 10,-6 0,6Z" fill="#{rnd.choice(["F06292","EC407A","FF80AB"])}"/></g></g>')
    elif efecto == "murcielagos":
        for _ in range(6):
            c.append(f'<g style="animation:vuela {rnd.uniform(6,11):.1f}s linear {-rnd.uniform(0,11):.1f}s infinite"><g transform="translate(0,{rnd.uniform(20,70):.0f}) scale({rnd.uniform(.5,.9):.2f})">'
                     f'<path d="M0,0 C-8,-10 -20,-10 -30,-2 C-22,-2 -18,4 -14,8 C-10,2 -4,2 0,6 C4,2 10,2 14,8 C18,4 22,-2 30,-2 C20,-10 8,-10 0,0Z" fill="#5d3a7a"/></g></g>')
    elif efecto in ("fuegos", "luces"):
        for _ in range(45):
            col = rnd.choice(["FFC107", "FFD54F", "FF7043", "B388FF", "40C4FF"] if efecto == "fuegos" else ["FFC107", "FFB300", "FFD54F"])
            c.append(f'<circle cx="{rnd.uniform(0,W):.0f}" cy="{rnd.uniform(8,SH-8):.0f}" r="{rnd.uniform(1.5,3.5):.1f}" fill="#{col}" '
                     f'style="animation:titila {rnd.uniform(.8,2):.1f}s {rnd.uniform(0,2):.1f}s infinite"/>')
    else:
        return ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {SH}" width="{W}" height="{SH}" role="img" aria-label="">'
            f'<style>{est}</style><defs><clipPath id="m"><rect width="{W}" height="{SH}"/></clipPath></defs><g clip-path="url(#m)">{"".join(c)}</g></svg>')
