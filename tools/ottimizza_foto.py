"""
Migliora e alleggerisce le foto di Lorenzo per il sito.

Uso:
    python tools/ottimizza_foto.py FOTO_STUDIO.png FOTO_RITRATTO.png

Crea in static/img/:
    lorenzo-studio.webp    (copertina, 1120x1400)
    lorenzo-ritratto.webp  (sezione "Il mio studio", 1040x1300)

Cosa fa: corregge l'orientamento, bilancia luminosità e contrasto senza esagerare,
toglie la dominante di colore, aumenta leggermente la nitidezza, ritaglia in verticale
4:5 tenendo il viso in alto e salva in WebP (in genere 60-150 KB invece di 1-3 MB).
Richiede: pip install pillow
"""
import sys
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter, ImageOps, ImageStat

DEST = Path(__file__).resolve().parent.parent / "static" / "img"


def bilancia_bianco(img: Image.Image) -> Image.Image:
    """Grey-world leggero: riduce le dominanti (luce gialla o blu) del 60%."""
    r, g, b = ImageStat.Stat(img).mean[:3]
    media = (r + g + b) / 3
    fattori = [1 + 0.6 * (media / c - 1) if c else 1 for c in (r, g, b)]
    canali = [ch.point(lambda v, f=f: max(0, min(255, int(v * f)))) for ch, f in zip(img.split()[:3], fattori)]
    return Image.merge("RGB", canali)


def migliora(src: Path, nome: str, larghezza: int):
    img = Image.open(src)
    img = ImageOps.exif_transpose(img)
    if img.mode in ("RGBA", "LA", "P"):
        fondo = Image.new("RGB", img.size, (19, 35, 63))  # blu del sito al posto della trasparenza
        img = img.convert("RGBA")
        fondo.paste(img, mask=img.split()[-1])
        img = fondo
    img = img.convert("RGB")

    img = bilancia_bianco(img)
    img = ImageOps.autocontrast(img, cutoff=0.5, preserve_tone=True)
    luminosita = ImageStat.Stat(img.convert("L")).mean[0]
    if luminosita < 105:
        img = ImageEnhance.Brightness(img).enhance(min(1.25, 115 / luminosita))
    img = ImageEnhance.Color(img).enhance(1.05)
    img = ImageEnhance.Contrast(img).enhance(1.05)

    # ritaglio 4:5 verticale, con il taglio spostato verso il basso (il viso resta in alto)
    w, h = img.size
    rapporto = 4 / 5
    if w / h > rapporto:
        nuova_w = int(h * rapporto)
        x = (w - nuova_w) // 2
        img = img.crop((x, 0, x + nuova_w, h))
    else:
        nuova_h = int(w / rapporto)
        y = int((h - nuova_h) * 0.15)
        img = img.crop((0, y, w, y + nuova_h))

    altezza = int(larghezza / rapporto)
    if img.width > larghezza:
        img = img.resize((larghezza, altezza), Image.LANCZOS)
    img = img.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=3))

    DEST.mkdir(parents=True, exist_ok=True)
    out = DEST / f"{nome}.webp"
    img.save(out, "WEBP", quality=82, method=6)
    print(f"{src.name} -> {out.relative_to(DEST.parent.parent)} ({out.stat().st_size // 1024} KB, {img.width}x{img.height})")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    migliora(Path(sys.argv[1]), "lorenzo-studio", 1120)
    if len(sys.argv) > 2:
        migliora(Path(sys.argv[2]), "lorenzo-ritratto", 1040)
