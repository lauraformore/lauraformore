"""Cambia los colores y el mensaje del perfil segun la fecha.

Cubre festivos de Colombia, festivos federales de EE. UU. y dias internacionales.
Lee README.template.md y README.en.template.md y escribe README.md y README.en.md.

Uso:
    python scripts/tema.py               # fecha de hoy en Colombia
    python scripts/tema.py 2027-03-17    # probar una fecha
    python scripts/tema.py --listar 2027 # ver el calendario de temas de un anio
"""
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import quote_plus
from zoneinfo import ZoneInfo

import holidays

sys.path.insert(0, str(Path(__file__).resolve().parent))
import banner  # noqa: E402
import notebook  # noqa: E402
import recorrido  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
BASE = (("3D0A18", "800020", "B03A5B"), "F8E3A1")  # borgona y amarillo mantequilla

# Paletas reutilizables: (tres colores del degradado, color del texto animado)
EEUU = (("B22234", "3C3B6E", "0A3161"), "FFFFFF")
COLOMBIA = (("FCD116", "003893", "CE1126"), "FCD116")
CIENCIA = (("1A237E", "283593", "5C6BC0"), "7986CB")
NATURALEZA = (("1B5E20", "2E7D32", "66BB6A"), "81C784")
OCEANO = (("01579B", "0277BD", "4FC3F7"), "4FC3F7")
ROSA = (("880E4F", "C2185B", "F06292"), "F06292")
MORADO = (("4A148C", "6A1B9A", "AB47BC"), "BA68C8")
OTONIO = (("4E2A04", "A0522D", "E67E22"), "F39C12")
DORADO = (("000000", "1C1C3C", "B8860B"), "D4AF37")

# ---------------------------------------------------------------------------
# Fechas fijas (mes, dia): paleta, mensaje en espanol, mensaje en ingles
# ---------------------------------------------------------------------------
FIJAS = {
    (1, 24): (CIENCIA, "Día Internacional de la Educación", "International Day of Education"),
    (1, 28): (CIENCIA, "Día de la Protección de Datos", "Data Privacy Day"),
    (2, 4): (ROSA, "Día Mundial contra el Cáncer", "World Cancer Day"),
    (2, 11): (MORADO, "Día de la Mujer y la Niña en la Ciencia", "International Day of Women and Girls in Science"),
    (2, 14): (ROSA, "Feliz San Valentín", "Happy Valentine's Day", "corazones"),
    (2, 21): (CIENCIA, "Día Internacional de la Lengua Materna", "International Mother Language Day"),
    (3, 8): (MORADO, "Feliz Día de la Mujer", "Happy International Women's Day"),
    (3, 14): (OCEANO, "Feliz Día de Pi: 3.14159265...", "Happy Pi Day: 3.14159265..."),
    (3, 17): ((("0B3D0B", "009A49", "8BC34A"), "C5E1A5"), "Feliz Día de San Patricio", "Happy St. Patrick's Day", "confeti"),
    (3, 20): ((("F57F17", "FBC02D", "FFF176"), "FBC02D"), "Día Internacional de la Felicidad", "International Day of Happiness", "confeti"),
    (3, 21): (NATURALEZA, "Día Internacional de los Bosques", "International Day of Forests"),
    (3, 22): (OCEANO, "Día Mundial del Agua", "World Water Day"),
    (4, 1): ((("6A1B9A", "F57C00", "FBC02D"), "FBC02D"), "Feliz April Fools' Day", "Happy April Fools' Day", "confeti"),
    (4, 7): (NATURALEZA, "Día Mundial de la Salud", "World Health Day"),
    (4, 22): (NATURALEZA, "Feliz Día de la Tierra", "Happy Earth Day"),
    (4, 23): ((("3E2723", "5D4037", "A1887F"), "A1887F"), "Feliz Día del Idioma y del Libro", "Happy World Book Day"),
    (5, 4): ((("000000", "1A1A1A", "FFE81F"), "FFE81F"), "May the 4th be with you", "May the 4th be with you"),
    (5, 15): (OTONIO, "Feliz Día del Maestro", "Happy Teachers' Day in Colombia"),
    (6, 5): (NATURALEZA, "Día Mundial del Medio Ambiente", "World Environment Day"),
    (6, 8): (OCEANO, "Día Mundial de los Océanos", "World Oceans Day"),
    (6, 23): (MORADO, "Día Internacional de la Mujer en la Ingeniería", "International Women in Engineering Day"),
    (7, 30): ((("E65100", "FB8C00", "FFB74D"), "FFB74D"), "Día Internacional de la Amistad", "International Day of Friendship", "corazones"),
    (8, 12): (CIENCIA, "Día Internacional de la Juventud", "International Youth Day"),
    (9, 21): ((("0D47A1", "1976D2", "90CAF9"), "90CAF9"), "Día Internacional de la Paz", "International Day of Peace"),
    (10, 5): (OTONIO, "Día Mundial de los Docentes", "World Teachers' Day"),
    (10, 10): (NATURALEZA, "Día Mundial de la Salud Mental", "World Mental Health Day"),
    (11, 2): ((("311B92", "E65100", "FFB300"), "FFB300"), "Día de los Muertos", "Day of the Dead", "luces"),
    (11, 10): (CIENCIA, "Día Mundial de la Ciencia", "World Science Day"),
    (11, 19): (MORADO, "Día Internacional del Hombre", "International Men's Day"),
    (12, 10): (OCEANO, "Día de los Derechos Humanos", "Human Rights Day"),
}

# Festivos federales de EE. UU. (nombre en la libreria holidays): paleta y mensajes
EEUU_FESTIVOS = {
    "Martin Luther King Jr. Day": (MORADO, "Día de Martin Luther King Jr.", "Martin Luther King Jr. Day"),
    "Washington's Birthday": (EEUU, "Día de los Presidentes (EE. UU.)", "Happy Presidents' Day"),
    "Memorial Day": (EEUU, "Memorial Day (EE. UU.)", "Memorial Day"),
    "Juneteenth National Independence Day": ((("000000", "B71C1C", "1B5E20"), "EF5350"), "Juneteenth (EE. UU.)", "Happy Juneteenth"),
    "Independence Day": (EEUU, "Feliz 4 de Julio", "Happy 4th of July", "fuegos"),
    "Labor Day": (EEUU, "Labor Day (EE. UU.)", "Happy Labor Day"),
    "Columbus Day": (EEUU, "Día de los Pueblos Indígenas (EE. UU.)", "Indigenous Peoples' Day"),
    "Veterans Day": (EEUU, "Día de los Veteranos (EE. UU.)", "Veterans Day"),
    "Thanksgiving Day": (OTONIO, "Feliz Día de Acción de Gracias", "Happy Thanksgiving", "confeti"),
}


def pascua(anio):
    a, b, c = anio % 19, anio // 100, anio % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    return date(anio, (h + l - 7 * m + 114) // 31, (h + l - 7 * m + 114) % 31 + 1)


def enesimo_dia(anio, mes, dia_semana, n):
    """n-esimo dia de la semana del mes (lunes=0)."""
    d = date(anio, mes, 1)
    d += timedelta(days=(dia_semana - d.weekday()) % 7)
    return d + timedelta(weeks=n - 1)


def primer_dia_de(festivos, texto):
    dias = sorted(d for d, n in festivos.items() if texto in n and "observed" not in n)
    return dias[0] if dias else None


def elegir(hoy):
    """Devuelve (paleta, mensaje_es, mensaje_en) o None. El orden define la prioridad."""
    a, md = hoy.year, (hoy.month, hoy.day)
    co = holidays.Colombia(years=a, language="es")
    eeuu = holidays.US(years=a)
    ceniza = pascua(a) - timedelta(days=46)
    anio_nuevo = a + 1 if hoy.month == 12 else a

    # 1. Celebraciones de varios dias y propias de Colombia
    if md == (12, 31) or (hoy.month == 1 and hoy.day <= 6):
        return DORADO, f"Feliz Año {anio_nuevo}", f"Happy New Year {anio_nuevo}", "fuegos"
    if ceniza - timedelta(days=4) <= hoy < ceniza:
        return (("C8102E", "F2A900", "00843D"), "F2A900"), "Carnaval de Barranquilla: quien lo vive es quien lo goza", "Barranquilla Carnival is here", "confeti"
    if pascua(a) - timedelta(days=7) <= hoy <= pascua(a):
        return (("311B92", "4527A0", "7E57C2"), "9575CD"), "Feliz Semana Santa", "Happy Easter", "luces"
    if md in [(7, 20), (8, 7)]:
        return COLOMBIA, f"Viva Colombia: {co.get(hoy)}", "Happy Colombian national holiday", "fuegos"
    if md == (12, 7):
        return (("1A1A2E", "8D5B00", "F4A300"), "FFC107"), "Feliz Día de las Velitas", "Happy Day of the Little Candles", "luces"
    if hoy.month == 12 and 8 <= hoy.day <= 30:
        return (("7F0000", "B71C1C", "0B6623"), "E6B325"), "Feliz Navidad", "Merry Christmas", "nieve"

    # 2. Fechas moviles
    if hoy == enesimo_dia(a, 5, 6, 2):
        return ROSA, "Feliz Día de la Madre", "Happy Mother's Day", "corazones"
    if hoy == enesimo_dia(a, 6, 6, 3):
        return OCEANO, "Feliz Día del Padre", "Happy Father's Day", "confeti"
    if hoy == enesimo_dia(a, 9, 5, 3):
        return (("B71C1C", "E53935", "FFCDD2"), "EF5350"), "Feliz Día del Amor y la Amistad", "Happy Love and Friendship Day", "corazones"
    if hoy.timetuple().tm_yday == 256:
        return (("0B3D0B", "1B5E20", "00C853"), "00E676"), "Feliz Día del Programador", "Happy Programmers' Day"
    if hoy == enesimo_dia(a, 10, 1, 2):
        return MORADO, "Día de Ada Lovelace: mujeres en STEM", "Ada Lovelace Day"
    if hoy == primer_dia_de(holidays.China(years=a, language="en_US"), "Spring Festival"):
        return (("8B0000", "C62828", "FFD700"), "FFD700"), "Feliz Año Nuevo Lunar", "Happy Lunar New Year", "fuegos"
    if hoy == primer_dia_de(holidays.India(years=a), "Diwali"):
        return (("4A0E4E", "B8860B", "FF9800"), "FFB300"), "Feliz Diwali", "Happy Diwali", "luces"
    if hoy.month == 10 and hoy.day >= 25:
        return (("120A1F", "4A148C", "FF6F00"), "FF9100"), "Feliz Halloween", "Happy Halloween", "murcielagos"
    if hoy in eeuu and "Thanksgiving" in eeuu.get(hoy):
        return EEUU_FESTIVOS["Thanksgiving Day"]
    if hoy - timedelta(days=1) in eeuu and "Thanksgiving" in eeuu.get(hoy - timedelta(days=1)):
        return (("000000", "212121", "FFD600"), "FFD600"), "Black Friday", "Black Friday", "confeti"

    # 3. Dias internacionales de fecha fija
    if md in FIJAS:
        return FIJAS[md]

    # 4. Festivos de EE. UU. (sin los dias "observed")
    nombre_eeuu = eeuu.get(hoy, "")
    for clave, tema in EEUU_FESTIVOS.items():
        if clave in nombre_eeuu and "observed" not in nombre_eeuu:
            return tema

    # 5. Cualquier otro festivo de Colombia
    if hoy in co:
        nombre = co.get(hoy).replace(" (observado)", "")
        return BASE, f"Feliz festivo: {nombre}", "Happy holiday in Colombia", "confeti"
    return None


SUBTITULO = {"es": "Ciencia de Datos \u00b7 Desarrollo Web", "en": "Data Science \u00b7 Web Development"}


def generar(hoy):
    tema = elegir(hoy)
    (colores, tc), msg = (tema[0], {"es": tema[1], "en": tema[2]}) if tema else (BASE, None)
    efecto = tema[3] if tema and len(tema) > 3 else ("datos" if tema else "fluido")
    carpeta = RAIZ / "assets" / "banner"
    carpeta.mkdir(parents=True, exist_ok=True)
    for idioma in ("es", "en"):
        if msg:
            svg = banner.generar_svg(efecto, colores, "Laura Rivera Figueredo", msg[idioma], tc, hoy.toordinal(), SUBTITULO[idioma].upper())
        else:
            svg = banner.generar_svg(efecto, colores, "Laura Rivera Figueredo", SUBTITULO[idioma], tc, hoy.toordinal())
        (carpeta / f"banner-{idioma}.svg").write_text(svg, encoding="utf-8")
    version = hoy.strftime("%Y%m%d")
    conteo = notebook.repos_por_lenguaje()
    for idioma in ("es", "en"):
        (carpeta / f"notebook-{idioma}.svg").write_text(notebook.generar(idioma, conteo), encoding="utf-8")
        titulo_rec = "Mi recorrido" if idioma == "es" else "My journey"
        (carpeta / f"recorrido-{idioma}.svg").write_text(recorrido.generar(idioma, banner._foto("fluido"), titulo_rec), encoding="utf-8")
    sep_svg = banner.generar_separador(efecto, colores, hoy.toordinal() + 7)
    if sep_svg:
        (carpeta / "separador.svg").write_text(sep_svg, encoding="utf-8")
        url_sep = f"https://raw.githubusercontent.com/lauraformore/lauraformore/main/assets/banner/separador.svg?v={version}"
        separador = f'<img src="{url_sep}" width="100%" alt=""/>\n\n'
    else:
        separador = ""
    for plantilla, salida, idioma in [("README.template.md", "README.md", "es"), ("README.en.template.md", "README.en.md", "en")]:
        texto = (RAIZ / plantilla).read_text(encoding="utf-8")
        linea = quote_plus(msg[idioma]) + ";" if msg else ""
        etiqueta = quote_plus(msg[idioma]).replace("+", "%20").replace("-", "--").replace("_", "__") if msg else ""
        aviso = f'\n<img src="https://img.shields.io/badge/{etiqueta}-{colores[2]}?style=for-the-badge"/>\n' if msg else ""
        url_banner = f"https://raw.githubusercontent.com/lauraformore/lauraformore/main/assets/banner/banner-{idioma}.svg?v={version}"
        url_rec = f"https://raw.githubusercontent.com/lauraformore/lauraformore/main/assets/banner/recorrido-{idioma}.svg?v={version}"
        url_nb = f"https://raw.githubusercontent.com/lauraformore/lauraformore/main/assets/banner/notebook-{idioma}.svg?v={version}"
        for k, v in {"BANNER": url_banner, "RECORRIDO": f'<img src="{url_rec}" width="100%" alt="Recorrido"/>', "NOTEBOOK": f'<img src="{url_nb}" width="100%" alt="Notebook"/>', "SEPARADOR": separador, "C1": colores[0], "C2": colores[1], "C3": colores[2], "TC": tc, "LINEA": linea, "AVISO": aviso}.items():
            texto = texto.replace("{{" + k + "}}", v)
        (RAIZ / salida).write_text(texto, encoding="utf-8")
    return (msg["es"] if msg else "(tema normal)") + f"  [{efecto}]"


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--listar":
        anio = int(sys.argv[2])
        d = date(anio, 1, 1)
        while d.year == anio:
            t = elegir(d)
            if t:
                print(d, t[1])
            d += timedelta(days=1)
        sys.exit()
    hoy = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.now(ZoneInfo("America/Bogota")).date()
    print(hoy, generar(hoy))
