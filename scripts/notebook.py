"""Tarjeta animada estilo Jupyter: el codigo se escribe solo y luego crece una grafica
con los repositorios de Laura por lenguaje (datos reales de la API de GitHub)."""
import json
import os
import urllib.request
from xml.sax.saxutils import escape

W = 1200
MONO = "'Fira Code', 'JetBrains Mono', Consolas, 'Courier New', monospace"
SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"

# colores del resaltado de sintaxis (borgona y mantequilla)
C = {"kw": "F48FB1", "fn": "F8E3A1", "str": "B5E3A1", "txt": "EDE3D6", "num": "FFB86C", "com": "9A8A90", "op": "D7A9E3"}

RESPALDO = {"Jupyter Notebook": 5, "HTML": 4, "Python": 2, "Java": 2, "Processing": 2, "CSS": 1, "GDScript": 1}


def repos_por_lenguaje(usuario="lauraformore"):
    """Cuenta los repositorios propios (sin forks) por lenguaje principal."""
    try:
        req = urllib.request.Request(f"https://api.github.com/users/{usuario}/repos?per_page=100",
                                     headers={"Accept": "application/vnd.github+json",
                                              **({"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"} if os.environ.get("GITHUB_TOKEN") else {})})
        datos = json.load(urllib.request.urlopen(req, timeout=15))
        conteo = {}
        for r in datos:
            if not r.get("fork") and r.get("language"):
                conteo[r["language"]] = conteo.get(r["language"], 0) + 1
        return conteo or RESPALDO
    except Exception:
        return RESPALDO


CODIGO = {
    "es": [
        [("from", "kw"), (" uninorte ", "txt"), ("import", "kw"), (" CientificaDeDatos", "fn")],
        [],
        [("laura", "txt"), (" = ", "op"), ("CientificaDeDatos", "fn"), ("(", "txt")],
        [("    nombre", "txt"), ("=", "op"), ('"Laura Rivera Figueredo"', "str"), (",", "txt")],
        [("    ciudad", "txt"), ("=", "op"), ('"Barranquilla"', "str"), (",", "txt")],
        [("    roles", "txt"), ("=", "op"), ("[", "txt"), ('"Data Science"', "str"), (", ", "txt"), ('"Web Dev"', "str"), (", ", "txt"), ('"VP @Singularity"', "str"), ("],", "txt")],
        [("    cafe_por_dia", "txt"), ("=", "op"), ("float", "kw"), ("(", "txt"), ('"inf"', "str"), ("),", "txt")],
        [(")", "txt")],
        [("laura", "txt"), (".repos.", "txt"), ("groupby", "fn"), ("(", "txt"), ('"lenguaje"', "str"), (").", "txt"), ("size", "fn"), ("().", "txt"), ("plot", "fn"), ("(", "txt"), ("kind", "txt"), ("=", "op"), ('"barh"', "str"), (")", "txt")],
    ],
    "en": [
        [("from", "kw"), (" uninorte ", "txt"), ("import", "kw"), (" DataScientist", "fn")],
        [],
        [("laura", "txt"), (" = ", "op"), ("DataScientist", "fn"), ("(", "txt")],
        [("    name", "txt"), ("=", "op"), ('"Laura Rivera Figueredo"', "str"), (",", "txt")],
        [("    city", "txt"), ("=", "op"), ('"Barranquilla, Colombia"', "str"), (",", "txt")],
        [("    roles", "txt"), ("=", "op"), ("[", "txt"), ('"Data Science"', "str"), (", ", "txt"), ('"Web Dev"', "str"), (", ", "txt"), ('"VP @Singularity"', "str"), ("],", "txt")],
        [("    coffee_per_day", "txt"), ("=", "op"), ("float", "kw"), ("(", "txt"), ('"inf"', "str"), ("),", "txt")],
        [(")", "txt")],
        [("laura", "txt"), (".repos.", "txt"), ("groupby", "fn"), ("(", "txt"), ('"language"', "str"), (").", "txt"), ("size", "fn"), ("().", "txt"), ("plot", "fn"), ("(", "txt"), ("kind", "txt"), ("=", "op"), ('"barh"', "str"), (")", "txt")],
    ],
}

TEXTOS = {"es": ("sobre_mi.ipynb", "Repositorios por lenguaje", "datos reales de GitHub, se actualiza cada día"),
          "en": ("about_me.ipynb", "Repositories by language", "live GitHub data, updated daily")}

PALETA_BARRAS = ["800020", "B03A5B", "C27BA0", "D7A9E3", "E0A030", "F8E3A1", "9AA14A", "F48FB1"]


def generar(idioma="es", conteo=None):
    conteo = conteo or RESPALDO
    lineas = CODIGO[idioma]
    titulo, titulo_graf, nota = TEXTOS[idioma]
    fs, alto_linea, x0 = 17, 27, 118
    ancho_char = fs * 0.6
    y_codigo = 96
    partes = []

    # escribir cada linea con una mascara que se abre caracter a caracter
    t, ritmo = 0.4, 0.02
    for i, segs in enumerate(lineas):
        y = y_codigo + i * alto_linea
        n = sum(len(s) for s, _ in segs)
        if not n:
            continue
        dur = max(n * ritmo, .25)
        texto = "".join(f'<tspan fill="#{C[k]}">{escape(s)}</tspan>' for s, k in segs)
        partes.append(
            f'<clipPath id="l{i}"><rect x="{x0}" y="{y-20}" width="{n*ancho_char+4:.0f}" height="26" '
            f'style="transform-box:fill-box;transform-origin:left;transform:scaleX(0);animation:escribe {dur:.2f}s steps({n}) {t:.2f}s forwards"/></clipPath>'
            f'<text x="{x0}" y="{y}" font-family="{MONO}" font-size="{fs}" xml:space="preserve" clip-path="url(#l{i})">{texto}</text>')
        t += dur + .06
    fin_codigo = t
    alto_cod = len(lineas) * alto_linea + 30
    y_out = y_codigo + alto_cod + 10

    # salida: grafica de barras horizontal
    datos = sorted(conteo.items(), key=lambda kv: -kv[1])[:7]
    maximo = max(v for _, v in datos)
    barra_h, sep = 26, 10
    gx, gw = 330, 640
    gy = y_out + 58
    barras = []
    for j, (lang, v) in enumerate(datos):
        y = gy + j * (barra_h + sep)
        w = gw * v / maximo
        d = fin_codigo + .5 + j * .12
        col = PALETA_BARRAS[j % len(PALETA_BARRAS)]
        barras.append(
            f'<text x="{gx-14}" y="{y+18}" text-anchor="end" font-family="{SANS}" font-size="15" fill="#EDE3D6" style="opacity:0;animation:aparece .4s {d:.2f}s forwards">{escape(lang)}</text>'
            f'<rect x="{gx}" y="{y}" width="{w:.0f}" height="{barra_h}" rx="6" fill="#{col}" '
            f'style="transform-box:fill-box;transform-origin:left;transform:scaleX(0);animation:crece 1.1s cubic-bezier(.2,.9,.3,1.2) {d:.2f}s forwards"/>'
            f'<text x="{gx+w+10:.0f}" y="{y+18}" font-family="{MONO}" font-size="15" font-weight="700" fill="#F8E3A1" style="opacity:0;animation:aparece .4s {d+.9:.2f}s forwards">{v}</text>')
    H = gy + len(datos) * (barra_h + sep) + 46

    cursor_y = y_codigo + (len(lineas) - 1) * alto_linea
    ultimo = sum(len(s) for s, _ in lineas[-1])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(titulo)}">
<style>
@keyframes escribe{{to{{transform:scaleX(1)}}}}
@keyframes crece{{to{{transform:scaleX(1)}}}}
@keyframes aparece{{to{{opacity:1}}}}
@keyframes parpadeo{{50%{{opacity:0}}}}
</style>
<defs><linearGradient id="fondo" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1E0A12"/><stop offset="1" stop-color="#2A0F1B"/></linearGradient></defs>
<rect width="{W}" height="{H}" rx="18" fill="url(#fondo)" stroke="#B03A5B" stroke-opacity=".5"/>
<rect width="{W}" height="44" rx="18" fill="#3D0A18"/><rect y="26" width="{W}" height="18" fill="#3D0A18"/>
<circle cx="28" cy="22" r="7" fill="#FF5F57"/><circle cx="50" cy="22" r="7" fill="#FEBC2E"/><circle cx="72" cy="22" r="7" fill="#28C840"/>
<text x="{W/2}" y="28" text-anchor="middle" font-family="{MONO}" font-size="15" fill="#F8E3A1">{escape(titulo)}</text>
<text x="{W-24}" y="28" text-anchor="end" font-family="{SANS}" font-size="13" fill="#C27BA0">Python 3 (ipykernel)</text>
<rect x="24" y="64" width="{W-48}" height="{alto_cod}" rx="10" fill="#14060C" stroke="#800020" stroke-opacity=".6"/>
<text x="38" y="{y_codigo}" font-family="{MONO}" font-size="15" fill="#C27BA0">In [1]:</text>
{"".join(partes)}
<rect x="{x0 + ultimo*ancho_char + 4:.0f}" y="{cursor_y-17}" width="9" height="21" fill="#F8E3A1" style="opacity:0;animation:aparece .1s {fin_codigo-.2:.2f}s forwards, parpadeo 1s step-end {fin_codigo:.2f}s infinite"/>
<g style="opacity:0;animation:aparece .5s {fin_codigo+.2:.2f}s forwards">
  <text x="38" y="{y_out+26}" font-family="{MONO}" font-size="15" fill="#E0A030">Out[1]:</text>
  <text x="{gx}" y="{y_out+28}" font-family="{SANS}" font-size="19" font-weight="700" fill="#F8E3A1">{escape(titulo_graf)}</text>
  <text x="{gx}" y="{H-18}" font-family="{SANS}" font-size="13" fill="#9A8A90">{escape(nota)}</text>
</g>
{"".join(barras)}
</svg>'''


if __name__ == "__main__":
    c = repos_por_lenguaje()
    print(c)
