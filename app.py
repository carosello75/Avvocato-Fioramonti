"""
Sito dello Studio Legale Avv. Lorenzo Fioramonti - Flask.
Avvio in locale:  python app.py   ->  http://127.0.0.1:5000
"""
import hashlib
import logging
import os
import re
import smtplib
import ssl
import time
from collections import defaultdict, deque
from datetime import date, datetime
from email.message import EmailMessage
from email.utils import formataddr
from pathlib import Path

import markdown
from flask import (Flask, Response, abort, jsonify, redirect, render_template,
                   request, url_for)
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

import assistente
from studio import AREE, FAQ, STUDIO

BASE = Path(__file__).resolve().parent

# carica il file .env, se presente (senza dipendenze esterne)
_env = BASE / ".env"
if _env.exists():
    for _riga in _env.read_text(encoding="utf-8").splitlines():
        if "=" in _riga and not _riga.lstrip().startswith("#"):
            _k, _v = _riga.split("=", 1)
            if _v.strip():
                os.environ.setdefault(_k.strip(), _v.strip())

ARTICOLI_DIR = BASE / "content" / "articoli"

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "cambia-questa-chiave-in-produzione")
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 60 * 60 * 24 * 30  # 30 giorni per i file statici
app.url_map.strict_slashes = False
log = logging.getLogger("sito")

# ---------------------------------------------------------------- articoli

def _leggi_articolo(path: Path) -> dict:
    testo = path.read_text(encoding="utf-8")
    meta, corpo = {}, testo
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", testo, re.S)
    if m:
        for riga in m.group(1).splitlines():
            if ":" in riga:
                k, v = riga.split(":", 1)
                meta[k.strip()] = v.strip()
        corpo = m.group(2)
    html = markdown.markdown(corpo, extensions=["extra", "sane_lists"])
    parole = len(re.findall(r"\w+", corpo))
    return {
        "slug": path.stem,
        "titolo": meta.get("titolo", path.stem),
        "descrizione": meta.get("descrizione", ""),
        "data": date.fromisoformat(meta.get("data", "2026-01-01")),
        "aggiornato": date.fromisoformat(meta.get("aggiornato", meta.get("data", "2026-01-01"))),
        "area": meta.get("area", ""),
        "html": html,
        "minuti": max(1, round(parole / 200)),
    }


def articoli() -> list:
    lista = [_leggi_articolo(p) for p in ARTICOLI_DIR.glob("*.md")]
    return sorted(lista, key=lambda a: a["data"], reverse=True)

# ---------------------------------------------------------------- utilità template

MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
        "agosto", "settembre", "ottobre", "novembre", "dicembre"]


@app.template_filter("data_it")
def data_it(d):
    return f"{d.day} {MESI[d.month - 1]} {d.year}"


def _versione_statici() -> str:
    h = hashlib.md5()
    for p in sorted((BASE / "static").rglob("*.*")):
        if p.suffix in {".css", ".js"}:
            h.update(p.read_bytes())
    return h.hexdigest()[:8]


VERSIONE = _versione_statici()


def immagine(nome: str):
    """Restituisce l'URL di un'immagine in static/img se esiste, altrimenti None."""
    for ext in (".webp", ".jpg", ".jpeg", ".png"):
        if (BASE / "static" / "img" / f"{nome}{ext}").exists():
            return url_for("static", filename=f"img/{nome}{ext}", v=VERSIONE)
    return None


@app.context_processor
def contesto():
    return {
        "S": STUDIO, "AREE": AREE, "anno": date.today().year,
        "anni_attivita": date.today().year - STUDIO["attivo_dal"],
        "v": VERSIONE, "immagine": immagine,
        "ai_attiva": assistente.ai_attiva(),
        "statico": app.config.get("STATICO", False),
        "canonical": STUDIO["sito"] + request.path.rstrip("/") if request.path != "/" else STUDIO["sito"] + "/",
    }

# ---------------------------------------------------------------- pagine

@app.route("/")
def home():
    return render_template("home.html", faq=FAQ, articoli=articoli()[:4],
                           token=_nuovo_token(), form={}, errori={})


@app.route("/servizi")
def servizi():
    return render_template("servizi.html")


@app.route("/articoli")
def elenco_articoli():
    return render_template("articoli.html", articoli=articoli())


@app.route("/articoli/<slug>")
def articolo(slug):
    if not re.fullmatch(r"[a-z0-9-]+", slug) or not (ARTICOLI_DIR / f"{slug}.md").exists():
        abort(404)
    a = _leggi_articolo(ARTICOLI_DIR / f"{slug}.md")
    altri = [x for x in articoli() if x["slug"] != slug][:3]
    area = next((x for x in AREE if x["slug"] == a["area"]), None)
    return render_template("articolo.html", a=a, altri=altri, area=area)


@app.route("/privacy-policy")
def privacy():
    return render_template("privacy.html", aggiornata=date(2026, 12, 12))


@app.route("/cookie-policy")
def cookie():
    return render_template("cookie.html", aggiornata=date(2026, 12, 12))

# ---------------------------------------------------------------- modulo contatti
# Nessun cookie: il token anti-spam è firmato e viaggia in un campo nascosto.

firmatore = URLSafeTimedSerializer(app.config["SECRET_KEY"], salt="modulo-contatti")
_invii = defaultdict(deque)  # limite invii per IP (in memoria)

MATERIE = ["Diritto civile", "Diritto penale", "Risarcimento del danno", "Infortunio sul lavoro",
           "Diritto di famiglia", "Successioni", "Altro"]


def _nuovo_token():
    return firmatore.dumps({"t": time.time()})


def _ip():
    return (request.headers.get("X-Forwarded-For", request.remote_addr or "") .split(",")[0].strip())


def _troppi(ip, limite, finestra):
    ora = time.time()
    coda = _invii[ip]
    while coda and ora - coda[0] > finestra:
        coda.popleft()
    if len(coda) >= limite:
        return True
    coda.append(ora)
    return False


def _invia_email(form):
    host = os.environ.get("SMTP_HOST")
    if not host:
        raise RuntimeError("SMTP non configurato")
    msg = EmailMessage()
    msg["Subject"] = f"Richiesta dal sito: {form['materia']} - {form['nome']}"
    msg["From"] = formataddr(("Sito Studio Fioramonti", os.environ.get("SMTP_FROM", os.environ.get("SMTP_USER", ""))))
    msg["To"] = os.environ.get("CONTATTI_DESTINATARIO", STUDIO["email"])
    msg["Reply-To"] = form["email"]
    msg.set_content(
        f"Nome: {form['nome']}\nEmail: {form['email']}\nTelefono: {form['telefono'] or '-'}\n"
        f"Materia: {form['materia']}\nData: {datetime.now():%d/%m/%Y %H:%M}\n\n{form['messaggio']}\n\n"
        "-- Consenso al trattamento dei dati: accettato (privacy policy del sito)."
    )
    porta = int(os.environ.get("SMTP_PORT", "465"))
    contesto_ssl = ssl.create_default_context()
    if porta == 465:
        with smtplib.SMTP_SSL(host, porta, context=contesto_ssl, timeout=20) as s:
            s.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
            s.send_message(msg)
    else:
        with smtplib.SMTP(host, porta, timeout=20) as s:
            s.starttls(context=contesto_ssl)
            s.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
            s.send_message(msg)


@app.route("/contatti", methods=["GET", "POST"])
def contatti():
    if request.method == "GET":
        return render_template("contatti.html", token=_nuovo_token(), form={}, errori={},
                               inviato=request.args.get("inviato") == "1", materie=MATERIE)

    f = {k: (request.form.get(k) or "").strip() for k in
         ("nome", "email", "telefono", "materia", "messaggio", "privacy", "sito_web", "token")}
    errori = {}

    # anti-spam: campo nascosto, token firmato, tempo minimo di compilazione, limite per IP
    spam = bool(f["sito_web"])
    try:
        dati = firmatore.loads(f["token"], max_age=60 * 60 * 3)
        if time.time() - dati["t"] < 3:
            spam = True
    except (BadSignature, SignatureExpired):
        errori["generale"] = "La pagina è rimasta aperta troppo a lungo. Inviate di nuovo il modulo."
    if spam:
        return redirect(url_for("contatti", inviato=1) + "#modulo")  # il bot non sa di essere stato scartato
    if _troppi(_ip(), 5, 3600):
        errori["generale"] = "Avete inviato troppe richieste. Riprovate più tardi oppure telefonate."

    if len(f["nome"]) < 2:
        errori["nome"] = "Inserite nome e cognome."
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", f["email"]):
        errori["email"] = "Inserite un indirizzo email valido, ad esempio nome@esempio.it."
    if f["telefono"] and not re.fullmatch(r"[0-9 +()./-]{6,20}", f["telefono"]):
        errori["telefono"] = "Il numero può contenere solo cifre, spazi e il prefisso +."
    if f["materia"] not in MATERIE:
        f["materia"] = "Altro"
    if len(f["messaggio"]) < 10:
        errori["messaggio"] = "Descrivete brevemente la questione (almeno 10 caratteri)."
    if len(f["messaggio"]) > 4000:
        errori["messaggio"] = "Il messaggio è troppo lungo: massimo 4000 caratteri."
    if not f["privacy"]:
        errori["privacy"] = "Per inviare la richiesta serve il consenso al trattamento dei dati."

    if not errori:
        try:
            _invia_email(f)
            return redirect(url_for("contatti", inviato=1) + "#modulo")
        except Exception as e:  # noqa: BLE001
            log.error("Invio email fallito: %s", e)
            errori["generale"] = (f"Al momento il messaggio non può essere inviato. Chiamate il "
                                  f"{STUDIO['telefono_visibile']} o scrivete a {STUDIO['email']}.")

    return render_template("contatti.html", token=_nuovo_token(), form=f, errori=errori,
                           inviato=False, materie=MATERIE), 400

# ---------------------------------------------------------------- assistente virtuale

@app.post("/api/assistente")
def api_assistente():
    if _troppi("ai-" + _ip(), 40, 3600):
        return jsonify({"risposta": "Avete fatto molte domande in poco tempo. Per continuare, "
                        f"contattate lo studio al {STUDIO['telefono_visibile']}."}), 429
    dati = request.get_json(silent=True) or {}
    storia = dati.get("storia") if isinstance(dati.get("storia"), list) else []
    return jsonify(assistente.rispondi(str(dati.get("messaggio", "")), storia))


@app.get("/api/assistente/avvio")
def api_assistente_avvio():
    return jsonify({
        "risposta": ("Buongiorno, sono l'assistente virtuale dello studio. Posso darvi informazioni su "
                     "servizi, costi, consulenze online e sede. Come posso aiutarvi?"),
        "avviso": assistente.AVVISO,
        "suggerimenti": assistente.SUGGERIMENTI_INIZIALI,
    })

# ---------------------------------------------------------------- SEO

@app.route("/robots.txt")
def robots():
    corpo = f"User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: {STUDIO['sito']}/sitemap.xml\n"
    return Response(corpo, mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap():
    oggi = date.today().isoformat()
    voci = [("/", oggi), ("/servizi", oggi), ("/articoli", oggi), ("/contatti", oggi),
            ("/privacy-policy", "2026-12-12"), ("/cookie-policy", "2026-12-12")]
    voci += [(f"/articoli/{a['slug']}", a["aggiornato"].isoformat()) for a in articoli()]
    xml = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, mod in voci:
        xml.append(f"<url><loc>{STUDIO['sito']}{path}</loc><lastmod>{mod}</lastmod></url>")
    xml.append("</urlset>")
    return Response("\n".join(xml), mimetype="application/xml")

# Redirect 301 dai vecchi indirizzi WordPress, per non perdere il posizionamento su Google
REDIRECT = {
    "/home": "/",
    "/avvocato-roma": "/",
    "/i-miei-servizi": "/servizi",
    "/blog": "/articoli",
    "/blog-2": "/articoli",
    "/cookie-policy-ue": "/cookie-policy",
    "/risarcimento-del-danno-roma": "/articoli/risarcimento-danno-roma",
    "/risarcimento-danno-incidente-stradale-roma": "/articoli/risarcimento-danno-roma",
    "/costi-consulenze-legali-roma": "/articoli/costi-consulenza-legale-roma",
    "/quanto-costa-consulenza-legale-roma-2026": "/articoli/costi-consulenza-legale-roma",
    "/infortunio-sul-lavoro-avvocato-roma": "/articoli/infortunio-sul-lavoro-roma",
    "/infortunio-sul-lavoro-senza-colpa-tutele": "/articoli/infortunio-sul-lavoro-roma",
    "/avvocati-online-consulenza-legale": "/articoli/consulenza-legale-online",
    "/consulenza-legale-online-privati": "/articoli/consulenza-legale-online",
    "/feed": "/articoli",
}


@app.before_request
def vecchi_indirizzi():
    path = request.path.rstrip("/") or "/"
    if path in REDIRECT:
        return redirect(REDIRECT[path], 301)
    if path.startswith(("/category/", "/tag/", "/author/")):
        return redirect("/articoli", 301)
    if path.startswith(("/wp-", "/xmlrpc.php")):
        abort(404)

# ---------------------------------------------------------------- sicurezza

@app.after_request
def intestazioni(resp):
    resp.headers["Content-Security-Policy"] = (
        "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
        "font-src 'self'; connect-src 'self'; frame-ancestors 'none'; form-action 'self'; "
        "base-uri 'self'; object-src 'none'")
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    resp.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=(), interest-cohort=()"
    resp.headers["X-Frame-Options"] = "DENY"
    if request.is_secure or request.headers.get("X-Forwarded-Proto") == "https":
        resp.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return resp


@app.errorhandler(404)
def non_trovata(e):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
