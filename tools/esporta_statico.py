"""
Esporta il sito come pagine statiche, per l'anteprima su GitHub Pages.

Uso:
    python tools/esporta_statico.py                       # base /Avvocato-Fioramonti
    python tools/esporta_statico.py --base ""             # sito statico alla radice di un dominio
    python tools/esporta_statico.py --uscita _anteprima

Nella versione statica l'assistente funziona in modalità guidata (le risposte sono calcolate
nel browser) e il modulo contatti è disattivato con un avviso.
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import assistente  # noqa: E402
from app import ARTICOLI_DIR, app  # noqa: E402


def dati_assistente(base: str) -> dict:
    def con_base(risposta):
        for l in risposta.get("link", []):
            if l["url"].startswith("/"):
                l["url"] = base + l["url"]
        return risposta

    regole = []
    for parole, fn in assistente._regole():
        testo, link = fn()
        regole.append({"parole": list(parole),
                       "risposta": con_base({"risposta": testo, "link": link, "contatti": assistente.CONTATTI})})
    predefinita = assistente.risposta_guidata("zzz")
    with app.test_request_context():
        avvio = app.view_functions["api_assistente_avvio"]().get_json()
    return {"avvio": avvio, "regole": regole, "predefinita": predefinita}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="/Avvocato-Fioramonti")
    ap.add_argument("--uscita", default=str(BASE_DIR / "_anteprima"))
    args = ap.parse_args()
    base = args.base.rstrip("/")
    out = Path(args.uscita)

    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    app.config["STATICO"] = True
    client = app.test_client()

    pagine = ["/", "/servizi", "/articoli", "/contatti", "/privacy-policy", "/cookie-policy"]
    pagine += [f"/articoli/{p.stem}" for p in ARTICOLI_DIR.glob("*.md")]
    for path in pagine:
        r = client.get(path, base_url="http://localhost" + base + "/")
        assert r.status_code == 200, (path, r.status_code)
        dest = out / path.strip("/") / "index.html" if path != "/" else out / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(r.data)
        print("pagina", path)

    r = client.get("/pagina-inesistente", base_url="http://localhost" + base + "/")
    (out / "404.html").write_bytes(r.data)
    for extra in ("/sitemap.xml", "/robots.txt"):
        (out / extra.strip("/")).write_bytes(client.get(extra).data)

    shutil.copytree(BASE_DIR / "static", out / "static")
    (out / "static" / "assistente.json").write_text(
        json.dumps(dati_assistente(base), ensure_ascii=False), encoding="utf-8")
    (out / ".nojekyll").write_text("")
    print(f"Fatto: {out}")


if __name__ == "__main__":
    main()
