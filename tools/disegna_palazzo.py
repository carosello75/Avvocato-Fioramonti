"""
Genera static/img/palazzo-giustizia.svg: disegno al tratto, stilizzato, della facciata
del Palazzo di Giustizia di Roma (Piazza Cavour), usato come copertina della home.
Uso: python tools/disegna_palazzo.py
"""
from pathlib import Path

W, H = 1600, 640
el = []


def r(x, y, w, h, extra=""):
    el.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}"{extra}/>')


def l(x1, y1, x2, y2, extra=""):
    el.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{extra}/>')


def p(d, extra=""):
    el.append(f'<path d="{d}"{extra}/>')


SOTTILE = ' stroke-width="0.8" opacity="0.7"'

# terreno e gradinata
for i, y in enumerate((600, 590, 580, 570)):
    l(60 + i * 14, y, W - 60 - i * 14, y)

# basamento bugnato
r(110, 470, 1380, 100)
for y in range(482, 570, 12):
    l(110, y, 630, y, SOTTILE)
    l(970, y, 1490, y, SOTTILE)

# corpo principale delle ali
r(130, 300, 1340, 170)
l(118, 300, 1482, 300)
l(112, 292, 1488, 292)
r(112, 284, 1376, 8, ' stroke-width="0.8"')

# padiglioni d'angolo
for x0 in (130, 1290):
    r(x0, 250, 180, 220)
    l(x0 - 10, 250, x0 + 190, 250)
    r(x0 - 6, 236, 192, 14)
    r(x0 + 30, 214, 120, 22)
    for k in range(3):
        cx = x0 + 32 + k * 50
        r(cx, 320, 26, 62)
        p(f"M{cx - 4} 320 L{cx + 13} 306 L{cx + 30} 320 Z", SOTTILE)
        r(cx, 400, 26, 52)
    for cx in (x0 + 4, x0 + 168):
        l(cx, 256, cx, 466, SOTTILE)
        l(cx + 8, 256, cx + 8, 466, SOTTILE)

# finestre delle ali (due ordini) e porte del basamento
for xa, xb in ((330, 620), (980, 1270)):
    x = xa
    while x + 26 <= xb:
        r(x, 320, 24, 60)
        p(f"M{x - 4} 320 Q{x + 12} 304 {x + 28} 320", SOTTILE)
        r(x, 400, 24, 50)
        l(x - 3, 452, x + 27, 452, SOTTILE)
        p(f"M{x + 4} 568 L{x + 4} 520 Q{x + 12} 508 {x + 20} 520 L{x + 20} 568", SOTTILE)
        x += 48

# corpo centrale avanzato
r(630, 200, 340, 370)
l(616, 200, 984, 200)
r(616, 188, 368, 12)
for i, x in enumerate((650, 676, 718, 744, 856, 882, 924, 950)):
    r(x, 300, 14, 250, ' stroke-width="1"')
    r(x - 4, 292, 22, 8, SOTTILE)
    r(x - 4, 550, 22, 8, SOTTILE)
l(640, 286, 960, 286)
# fascia alta del corpo centrale: tre finestre e cornice
l(640, 214, 960, 214, SOTTILE)
for x in (700, 788, 876):
    r(x, 228, 24, 40, SOTTILE)
    p(f"M{x - 4} 228 L{x + 12} 218 L{x + 28} 228", SOTTILE)
# grande portale ad arco
p("M752 570 L752 420 A48 48 0 0 1 848 420 L848 570", ' stroke-width="1.6"')
p("M764 570 L764 424 A36 36 0 0 1 836 424 L836 570", SOTTILE)
for x in (772, 790, 810, 828):
    l(x, 470, x, 570, SOTTILE)
# finestre del corpo centrale
for x in (694, 900):
    r(x, 330, 20, 70)
    r(x, 430, 20, 60)
# attico con iscrizione
r(640, 130, 320, 58)
r(660, 144, 280, 30, SOTTILE)
for x in range(676, 930, 20):
    l(x, 156, x + 12, 156, SOTTILE)
    l(x + 4, 163, x + 10, 163, SOTTILE)
r(626, 122, 348, 8)
# gruppi scultorei laterali sull'attico
for x0 in (642, 922):
    p(f"M{x0} 122 L{x0} 96 Q{x0 + 18} 80 {x0 + 36} 96 L{x0 + 36} 122", SOTTILE)
    el.append(f'<circle cx="{x0 + 18}" cy="88" r="6"{SOTTILE}/>')

# piedistallo e quadriga in bronzo
r(736, 100, 128, 22)
r(728, 94, 144, 6)
quadriga = (
    # quattro cavalli stilizzati
    "M744 94 L748 70 L752 58 L760 52 L764 60 L760 70 L768 94 "
    "M770 94 L774 68 L780 54 L788 48 L792 56 L786 68 L792 94 "
    "M808 94 L814 68 L822 54 L828 48 L832 56 L826 68 L830 94 "
    "M834 94 L840 70 L846 58 L852 52 L856 60 L850 70 L856 94 "
    # carro e figura alata
    "M786 94 Q800 80 814 94 "
    "M796 84 L798 50 L802 50 L804 84 "
    "M798 56 Q784 48 778 30 Q790 40 799 52 "
    "M802 56 Q816 48 822 30 Q810 40 801 52"
)
p(quadriga, ' stroke-width="1.4"')
el.append('<circle cx="800" cy="44" r="5"/>')

# statue dei giuristi lungo la gradinata
for x in (180, 300, 420, 540, 1060, 1180, 1300, 1420):
    r(x - 12, 584, 24, 16, SOTTILE)
    p(f"M{x - 7} 584 L{x - 5} 560 Q{x} 552 {x + 5} 560 L{x + 7} 584", SOTTILE)
    el.append(f'<circle cx="{x}" cy="548" r="5"{SOTTILE}/>')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
       f'preserveAspectRatio="xMidYMax slice" role="img" '
       f'aria-label="Disegno della facciata del Palazzo di Giustizia di Roma">'
       f'<g fill="none" stroke="#C9A96A" stroke-width="1.2" stroke-linejoin="round" '
       f'stroke-linecap="round">{"".join(el)}</g></svg>')

out = Path(__file__).resolve().parent.parent / "static" / "img" / "palazzo-giustizia.svg"
out.write_text(svg, encoding="utf-8")
print(f"Scritto {out} ({len(svg) // 1024} KB)")
