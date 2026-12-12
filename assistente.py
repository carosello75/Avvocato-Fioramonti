"""
Assistente virtuale dello studio.

Funziona in due modalità:
1. GUIDATA (predefinita, gratuita): risponde con testi preparati in base a parole chiave.
   Nessun dato esce dal server.
2. AI (facoltativa): se è impostata la variabile d'ambiente ANTHROPIC_API_KEY, le domande
   vengono passate a Claude con istruzioni rigide (solo informazioni generali sullo studio,
   nessun parere legale). Se l'API non risponde, si torna alla modalità guidata.
   ATTENZIONE: attivando la modalità AI i messaggi vengono inviati ad Anthropic (USA);
   la privacy policy lo indica automaticamente.
"""
import json
import os
import re
import unicodedata
import urllib.request

from studio import AREE, STUDIO

AVVISO = ("Le informazioni dell'assistente sono generali e non sono una consulenza legale. "
          "Non inserite dati personali o dettagli riservati del vostro caso.")

CONTATTI = [
    {"tipo": "tel", "testo": "Chiama lo studio"},
    {"tipo": "whatsapp", "testo": "Scrivi su WhatsApp"},
    {"tipo": "contatti", "testo": "Modulo di contatto"},
]

SUGGERIMENTI_INIZIALI = [
    "Quanto costa una consulenza?",
    "Ho avuto un incidente",
    "Separazione o divorzio",
    "Eredità",
    "Consulenza online",
    "Dove si trova lo studio?",
]


def _normalizza(testo: str) -> str:
    testo = unicodedata.normalize("NFKD", testo.lower())
    testo = "".join(c for c in testo if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]", " ", testo)


def _area(slug):
    return next(a for a in AREE if a["slug"] == slug)


def _risposta_area(slug, intro):
    a = _area(slug)
    elenco = "\n".join(f"• {v}" for v in a["voci"])
    return (f"{intro}\n\n{elenco}\n\nPer valutare il vostro caso serve vedere i documenti: "
            f"potete contattare lo studio e fissare una prima consulenza.",
            [{"tipo": "link", "testo": f"Approfondisci: {a['titolo']}", "url": f"/servizi#{a['slug']}"}])


def _regole():
    s = STUDIO
    return [
        (("urgente", "urgenza", "arrestat", "fermat", "perquisizion", "scadenza", "domani", "oggi"),
         lambda: (f"Se la questione è urgente o c'è una scadenza vicina, chiamate direttamente lo studio al "
                  f"{s['telefono_visibile']}. Per i termini processuali anche pochi giorni possono fare la differenza.",
                  [])),
        (("costo", "costa", "prezzo", "tariff", "preventiv", "parcella", "compens", "pagare", "gratuito patrocinio"),
         lambda: ("Il costo dipende dal tipo di questione e dal lavoro necessario. Prima di iniziare "
                  "ricevete sempre un preventivo scritto con attività, compenso e spese previste. "
                  "Se il vostro reddito è basso, si può verificare il diritto al patrocinio a spese dello Stato.",
                  [{"tipo": "link", "testo": "Leggi: quanto costa una consulenza", "url": "/articoli/costi-consulenza-legale-roma"}])),
        (("infortun", "inail", "lavoro", "cantiere", "datore"),
         lambda: ("Dopo un infortunio sul lavoro, oltre alle prestazioni INAIL, in alcuni casi si può chiedere "
                  "al datore di lavoro anche il danno differenziale. Conservate certificati, referti e i nomi "
                  "dei colleghi presenti.",
                  [{"tipo": "link", "testo": "Leggi: infortunio sul lavoro", "url": "/articoli/infortunio-sul-lavoro-roma"}])),
        (("incidente", "sinistr", "assicuraz", "risarc", "danno", "danni", "caduta", "buca", "malasanit", "medic"),
         lambda: _risposta_area("risarcimento-danni",
                                "Lo studio si occupa di risarcimento del danno. Ricordate che per i danni da "
                                "circolazione stradale il termine di prescrizione è in genere di due anni.")),
        (("separaz", "divorz", "affid", "mantenimento", "figli", "coniug", "famiglia", "unione civile", "convivenz"),
         lambda: _risposta_area("diritto-di-famiglia",
                                "Lo studio segue questioni di diritto di famiglia, tra cui:")),
        (("eredit", "succession", "testament", "erede", "eredi", "divisione", "legittim"),
         lambda: _risposta_area("successioni", "Lo studio si occupa di successioni, tra cui:")),
        (("penale", "denuncia", "querela", "reato", "indagat", "imputat", "processo penale", "garanzia", "polizia", "carabinier"),
         lambda: _risposta_area("diritto-penale",
                                "Lo studio si occupa di diritto penale. Se avete ricevuto un atto, contattate "
                                "subito lo studio: alcuni termini sono molto brevi.")),
        (("contratt", "credit", "debito", "decreto ingiuntivo", "affitto", "locaz", "sfratt", "condomin", "diffida", "civile"),
         lambda: _risposta_area("diritto-civile", "Lo studio si occupa di diritto civile, tra cui:")),
        (("online", "video", "distanza", "remoto", "telefon", "zoom", "skype", "teams"),
         lambda: ("Sì, le consulenze si possono fare anche per telefono o in videochiamata. "
                  "I documenti si inviano prima per email o PEC.",
                  [{"tipo": "link", "testo": "Leggi: consulenza online", "url": "/articoli/consulenza-legale-online"}])),
        (("dove", "indirizzo", "sede", "studio si trova", "parchegg", "arrivare", "mappa", "metro"),
         lambda: (f"Lo studio è in {s['indirizzo']}, {s['cap']} {s['citta']} ({s['zona']}). {s['note_sede']}",
                  [{"tipo": "link", "testo": "Apri la mappa", "url": s["mappa_url"]}])),
        (("orari", "orario", "appuntament", "quando", "ricev", "disponib"),
         lambda: ("Si riceve su appuntamento. Contattate lo studio per fissare un orario, anche per una "
                  "consulenza online.", [])),
        (("contatt", "telefono", "numero", "email", "mail", "whatsapp", "chiamare", "scrivere", "pec"),
         lambda: (f"Potete contattare lo studio al {s['telefono_visibile']} (anche su WhatsApp) "
                  f"oppure scrivere a {s['email']}.", [])),
        (("ciao", "buongiorno", "buonasera", "salve"),
         lambda: ("Buongiorno. Sono l'assistente virtuale dello studio. Posso darvi informazioni su servizi, "
                  "costi, consulenze online e su come raggiungere lo studio.", [])),
        (("grazie",),
         lambda: ("Prego. Se volete parlare direttamente con l'avvocato, usate i contatti qui sotto.", [])),
    ]


def risposta_guidata(messaggio: str) -> dict:
    testo = _normalizza(messaggio)
    for parole, fn in _regole():
        if any(p in testo for p in parole):
            risposta, link = fn()
            return {"risposta": risposta, "link": link, "contatti": CONTATTI}
    return {
        "risposta": ("Non sono sicuro di aver capito. Posso darvi informazioni su aree di competenza, "
                     "costi, consulenze online e sede dello studio. Per il vostro caso specifico è meglio "
                     "parlare direttamente con l'avvocato."),
        "link": [],
        "suggerimenti": SUGGERIMENTI_INIZIALI,
        "contatti": CONTATTI,
    }


# ---------------- Modalità AI (facoltativa) ----------------

def ai_attiva() -> bool:
    return bool(os.environ.get("ANTHROPIC_API_KEY"))


def _prompt_sistema() -> str:
    s = STUDIO
    aree = "\n".join(f"- {a['titolo']}: {a['breve']}" for a in AREE)
    return f"""Sei l'assistente virtuale del sito di {s['studio']}, {s['ordine']}.
Rispondi in italiano, con il Lei/voi di cortesia, in modo breve (massimo 90 parole), chiaro e sobrio.

Puoi dare SOLO:
- informazioni sullo studio e sulle aree di competenza;
- informazioni giuridiche di carattere generale, senza applicarle al caso concreto;
- indicazioni su come contattare lo studio.

Regole obbligatorie:
- Non dare pareri sul caso specifico, non valutare probabilità di successo, non fare promesse sui risultati.
- Non indicare cifre di compensi: spiega che viene sempre dato un preventivo scritto.
- Non fare confronti con altri avvocati e non usare toni promozionali.
- Se l'utente scrive dati personali o dettagli riservati, invitalo a non farlo e a contattare lo studio.
- Se c'è urgenza (arresto, scadenze, udienze), invita a telefonare subito.
- Se la domanda non riguarda questioni legali o lo studio, rispondi che puoi aiutare solo su questi temi.

Dati dello studio:
Sede: {s['indirizzo']}, {s['cap']} {s['citta']} ({s['zona']}). {s['note_sede']}
Telefono e WhatsApp: {s['telefono_visibile']}. Email: {s['email']}.
Si riceve su appuntamento; consulenze anche online (telefono o videochiamata).
Aree di competenza:
{aree}
"""


def risposta_ai(messaggio: str, storia: list) -> dict | None:
    chiave = os.environ.get("ANTHROPIC_API_KEY")
    if not chiave:
        return None
    messaggi = []
    for m in storia[-6:]:
        ruolo = "assistant" if m.get("ruolo") == "assistente" else "user"
        contenuto = str(m.get("testo", ""))[:800]
        if contenuto:
            messaggi.append({"role": ruolo, "content": contenuto})
    messaggi.append({"role": "user", "content": messaggio})
    # L'API richiede che il primo messaggio sia dell'utente e che i ruoli si alternino
    while messaggi and messaggi[0]["role"] != "user":
        messaggi.pop(0)
    pulita = []
    for m in messaggi:
        if pulita and pulita[-1]["role"] == m["role"]:
            pulita[-1]["content"] += "\n" + m["content"]
        else:
            pulita.append(m)

    corpo = json.dumps({
        "model": os.environ.get("ASSISTENTE_MODELLO", "claude-haiku-5-5"),
        "max_tokens": 400,
        "system": _prompt_sistema(),
        "messages": pulita,
    }).encode()
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages", data=corpo, method="POST",
        headers={"x-api-key": chiave, "anthropic-version": "2023-06-01",
                 "content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            dati = json.load(r)
        testo = "".join(b.get("text", "") for b in dati.get("content", []) if b.get("type") == "text").strip()
        if not testo:
            return None
        return {"risposta": testo, "link": [], "contatti": CONTATTI}
    except Exception:
        return None


def rispondi(messaggio: str, storia: list | None = None) -> dict:
    messaggio = (messaggio or "").strip()[:500]
    if not messaggio:
        return {"risposta": "Scrivete pure la vostra domanda.", "suggerimenti": SUGGERIMENTI_INIZIALI}
    if ai_attiva():
        r = risposta_ai(messaggio, storia or [])
        if r:
            return r
    return risposta_guidata(messaggio)
