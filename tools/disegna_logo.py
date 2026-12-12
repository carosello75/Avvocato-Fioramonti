"""
Genera il logo a sigillo dello studio:
  static/img/logo.svg                  (logo vettoriale)
  static/img/logo-512.png, apple-touch-icon.png (versioni raster, se è installato cairosvg)
Uso: python tools/disegna_logo.py
"""
import math
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
C = 256  # centro


def punto(r, gradi):
    a = math.radians(gradi)
    return C + r * math.cos(a), C - r * math.sin(a)


def arco_alto(r):  # da sinistra a destra passando in alto
    x1, y1 = punto(r, 180)
    x2, y2 = punto(r, 0)
    return f"M{x1:.1f} {y1:.1f} A{r} {r} 0 0 1 {x2:.1f} {y2:.1f}"


def arco_basso(r):  # da sinistra a destra passando in basso
    x1, y1 = punto(r, 180)
    x2, y2 = punto(r, 0)
    return f"M{x1:.1f} {y1:.1f} A{r} {r} 0 0 0 {x2:.1f} {y2:.1f}"


def rombo(x, y, s):
    return f'<path d="M{x} {y - s} L{x + s * 0.6} {y} L{x} {y + s} L{x - s * 0.6} {y} Z" fill="url(#{{p}}ottone)"/>'


def logo(p: str) -> str:
    """p = prefisso per gli id, così il logo può comparire più volte nella stessa pagina."""
    avorio = "#EEDDB3"
    parti = []
    # bilancia: colonna romana al centro, giogo, catene e piatti
    parti.append(f'''
  <g fill="none" stroke="{avorio}" stroke-linecap="round" stroke-linejoin="round">
    <!-- colonna -->
    <path d="M241 356 L271 356" stroke-width="5"/>
    <path d="M233 368 L279 368" stroke-width="6"/>
    <path d="M245 350 L245 178 M267 350 L267 178" stroke-width="4"/>
    <path d="M252 344 L252 184 M260 344 L260 184" stroke-width="1.6" opacity=".7"/>
    <path d="M238 178 L274 178 M236 170 Q256 160 276 170" stroke-width="4"/>
    <circle cx="256" cy="150" r="7" fill="{avorio}" stroke="none"/>
    <!-- giogo -->
    <path d="M164 176 Q256 152 348 176" stroke-width="5"/>
    <!-- catene -->
    <path d="M164 178 L134 262 M164 178 L194 262 M348 178 L318 262 M348 178 L378 262" stroke-width="1.8"/>
    <!-- piatti -->
    <path d="M126 262 Q164 296 202 262 Z" fill="{avorio}" stroke-width="2"/>
    <path d="M310 262 Q348 296 386 262 Z" fill="{avorio}" stroke-width="2"/>
  </g>
''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" role="img" aria-label="Logo dello Studio Legale Avv. Lorenzo Fioramonti">
  <defs>
    <linearGradient id="{p}ottone" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#F1DDA8"/><stop offset=".35" stop-color="#C9A462"/>
      <stop offset=".6" stop-color="#9E7838"/><stop offset=".85" stop-color="#D9BB7C"/><stop offset="1" stop-color="#A57C3C"/>
    </linearGradient>
    <radialGradient id="{p}fondo" cx=".5" cy=".38" r=".7">
      <stop offset="0" stop-color="#2B4470"/><stop offset=".6" stop-color="#16294A"/><stop offset="1" stop-color="#0C172B"/>
    </radialGradient>
    <path id="{p}alto" d="{arco_alto(194)}"/>
    <path id="{p}basso" d="{arco_basso(214)}"/>
  </defs>
  <circle cx="256" cy="256" r="252" fill="url(#{p}ottone)"/>
  <circle cx="256" cy="256" r="238" fill="#13233F"/>
  <circle cx="256" cy="256" r="231" fill="none" stroke="url(#{p}ottone)" stroke-width="1.5" opacity=".8"/>
  <circle cx="256" cy="256" r="172" fill="url(#{p}ottone)"/>
  <circle cx="256" cy="256" r="165" fill="url(#{p}fondo)"/>
  <text font-family="Spectral, 'Spectral SemiBold', Georgia, serif" font-weight="600" font-size="31" letter-spacing="3.5" fill="url(#{p}ottone)">
    <textPath href="#{p}alto" startOffset="50%" text-anchor="middle">AVV. LORENZO FIORAMONTI</textPath>
  </text>
  <text font-family="Spectral, 'Spectral SemiBold', Georgia, serif" font-weight="600" font-size="27" letter-spacing="6" fill="url(#{p}ottone)">
    <textPath href="#{p}basso" startOffset="50%" text-anchor="middle">STUDIO LEGALE ROMA</textPath>
  </text>
  {rombo(36, 256, 9).replace("{p}", p)}
  {rombo(476, 256, 9).replace("{p}", p)}
  {"".join(parti)}
</svg>'''


if __name__ == "__main__":
    svg = logo("lg-")
    (BASE / "static" / "img" / "logo.svg").write_text(svg, encoding="utf-8")
    try:
        import cairosvg
        raster = svg.replace("Spectral, 'Spectral SemiBold'", "Spectral SemiBold").replace('font-weight="600"', "").encode()
        cairosvg.svg2png(bytestring=raster, write_to=str(BASE / "static/img/logo-512.png"), output_width=512)
        cairosvg.svg2png(bytestring=raster, write_to=str(BASE / "static/img/apple-touch-icon.png"), output_width=180)
    except ImportError:
        print("cairosvg non installato: salto le versioni PNG")
    print("Logo generato")
