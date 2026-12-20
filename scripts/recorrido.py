"""'Mi recorrido': la munequita de Laura camina por un camino y cada hito se ilumina al pasar."""
import math
from xml.sax.saxutils import escape

W, H = 1200, 360
SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
DUR = 14  # segundos de un recorrido completo

HITOS = {
    "es": [
        ("2021", "Geo Expo-Física", "1er lugar · IoT calidad del aire"),
        ("2022", "Geo Expo-Física", "1er lugar · IoT nivel de arroyos"),
        ("2024", "Uninorte", "Empieza Ciencia de Datos"),
        ("2025", "W-STEM · Hack Club", "mentorAda y eventos tech"),
        ("2026", "Paper con DOI", "RegionalMAPEM · VP Singularity"),
        ("¿2027?", "Siguiente parada", "¿tu equipo?"),
    ],
    "en": [
        ("2021", "Geo Expo-Física", "1st place · air-quality IoT"),
        ("2022", "Geo Expo-Física", "1st place · flood IoT"),
        ("2024", "Uninorte", "Starts Data Science"),
        ("2025", "W-STEM · Hack Club", "mentorAda and tech events"),
        ("2026", "Paper with DOI", "RegionalMAPEM · VP Singularity"),
        ("2027?", "Next stop", "your team?"),
    ],
}
COLORES = ["C27BA0", "D7A9E3", "E0A030", "F48FB1", "B03A5B", "F8E3A1"]


def _camino():
    """Camino ondulado de izquierda a derecha y los puntos de cada hito."""
    xs = list(range(70, 1131, 10))
    pts = [(x, 190 + 46 * math.sin((x - 70) / 1060 * 3 * math.pi)) for x in xs]
    d = "M" + " L".join(f"{x},{y:.1f}" for x, y in pts)
    hitos_x = [110 + i * 196 for i in range(6)]
    hitos = [(x, 190 + 46 * math.sin((x - 70) / 1060 * 3 * math.pi)) for x in hitos_x]
    return d, hitos


def generar(idioma, foto_b64, titulo):
    d, puntos = _camino()
    partes = []
    for i, ((anio, nombre, detalle), (x, y)) in enumerate(zip(HITOS[idioma], puntos)):
        f = (x - 70) / 1060  # fraccion del recorrido en que la munequita pasa por aqui
        k = f"0;{max(f-.02,0):.3f};{f:.3f};{min(f+.08,1):.3f};1"
        col = COLORES[i]
        arriba = i % 2 == 0
        ty = y - 86 if arriba else y + 42
        final = i == len(puntos) - 1
        partes.append(f'''<g>
  <circle cx="{x:.0f}" cy="{y:.0f}" r="16" fill="#{col}" opacity=".25">
    <animate attributeName="r" values="16;16;34;16;16" keyTimes="{k}" dur="{DUR}s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values=".25;.25;.6;.25;.25" keyTimes="{k}" dur="{DUR}s" repeatCount="indefinite"/>
  </circle>
  <circle cx="{x:.0f}" cy="{y:.0f}" r="11" fill="#{col}" stroke="#1E0A12" stroke-width="3"/>
  {'<text x="%.0f" y="%.0f" text-anchor="middle" font-size="13" font-weight="800" fill="#1E0A12" font-family="%s">?</text>' % (x, y + 5, SANS) if final else ''}
  <g font-family="{SANS}" text-anchor="middle">
    <text x="{x:.0f}" y="{ty:.0f}" font-size="22" font-weight="800" fill="#{col}">{escape(anio)}</text>
    <text x="{x:.0f}" y="{ty + (20 if arriba else 20):.0f}" font-size="14" font-weight="700" fill="#EDE3D6">{escape(nombre)}</text>
    <text x="{x:.0f}" y="{ty + 38:.0f}" font-size="12" fill="#C9B8BE">{escape(detalle)}</text>
  </g>
</g>''')
    # confeti al llegar a la ultima parada
    xf, yf = puntos[-1]
    confeti = []
    for j in range(14):
        a = j / 14 * 2 * math.pi
        dx, dy = math.cos(a) * 46, math.sin(a) * 46
        confeti.append(f'<rect x="{xf-3:.0f}" y="{yf-3:.0f}" width="6" height="6" rx="1" fill="#{COLORES[j % 6]}" opacity="0">'
                       f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;.93;.95;.99;1" dur="{DUR}s" repeatCount="indefinite"/>'
                       f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;{dx:.0f} {dy:.0f};{dx:.0f} {dy:.0f}" keyTimes="0;.93;.99;1" dur="{DUR}s" repeatCount="indefinite"/></rect>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(titulo)}">
<defs>
  <linearGradient id="fr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1E0A12"/><stop offset="1" stop-color="#2E0F1D"/></linearGradient>
  <linearGradient id="via" x1="0" x2="1"><stop offset="0" stop-color="#800020"/><stop offset=".5" stop-color="#C27BA0"/><stop offset="1" stop-color="#F8E3A1"/></linearGradient>
  <clipPath id="mini"><circle r="34"/></clipPath>
</defs>
<rect width="{W}" height="{H}" rx="18" fill="url(#fr)" stroke="#B03A5B" stroke-opacity=".5"/>
<text x="36" y="44" font-family="{SANS}" font-size="20" font-weight="800" fill="#F8E3A1">{escape(titulo)}</text>
<path d="{d}" fill="none" stroke="#3D0A18" stroke-width="16" stroke-linecap="round"/>
<path d="{d}" fill="none" stroke="url(#via)" stroke-width="5" stroke-linecap="round" stroke-dasharray="2 12"/>
{"".join(partes)}
{"".join(confeti)}
<g>
  <animateMotion dur="{DUR}s" repeatCount="indefinite" path="{d}" keyPoints="0;1;1" keyTimes="0;.94;1" calcMode="linear"/>
  <g>
    <animateTransform attributeName="transform" type="translate" values="0 -2;0 -10;0 -2" dur=".5s" repeatCount="indefinite"/>
    <circle r="38" fill="#F8E3A1" stroke="#800020" stroke-width="4"/>
    <image href="data:image/jpeg;base64,{foto_b64}" xlink:href="data:image/jpeg;base64,{foto_b64}" x="-34" y="-34" width="68" height="68" clip-path="url(#mini)"/>
  </g>
  <ellipse cx="0" cy="38" rx="22" ry="5" fill="#000" opacity=".35"/>
</g>
</svg>'''
