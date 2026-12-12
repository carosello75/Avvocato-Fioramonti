"""
Dati dello studio: UNICO punto da modificare per nome, contatti e dati legali.
Tutte le pagine (footer, contatti, privacy, dati strutturati per Google) leggono da qui.

I campi vuoti ("") non vengono mostrati sul sito.
PRIMA DELLA MESSA ONLINE compilare almeno: piva, pec.
"""

STUDIO = {
    # Identità
    "avvocato": "Avv. Lorenzo Fioramonti",
    "nome_breve": "Lorenzo Fioramonti",
    "studio": "Studio Legale Avv. Lorenzo Fioramonti",
    "ordine": "Ordine degli Avvocati di Roma",
    "attivo_dal": 2000,  # anno di inizio attività a Roma (dal sito attuale: verificare)

    # Sede
    "indirizzo": "Viale delle Provincie, 184",
    "cap": "00162",
    "citta": "Roma",
    "provincia": "RM",
    "zona": "Quartiere Nomentano, vicino a Piazza Bologna",
    "note_sede": "Ampia disponibilità di parcheggio in zona.",
    "mappa_url": "https://www.google.com/maps/search/?api=1&query=Viale+delle+Provincie+184+00162+Roma",

    # Contatti
    "telefono": "+393392622102",          # formato per i link tel:
    "telefono_visibile": "339 262 2102",  # formato mostrato
    "whatsapp": "393392622102",           # solo cifre, con prefisso 39
    "email": "lorenzofioramonti@ordineavvocatiroma.org",
    "email_privacy": "lorenzofioramonti@ordineavvocatiroma.org",

    # Dati obbligatori per il professionista (D.Lgs. 70/2003, art. 7) - DA COMPILARE
    "piva": "",   # es. "12345678901"
    "pec": "",    # es. "lorenzofioramonti@ordineavvocatiroma.org.pec.it"
    "numero_albo": "",  # facoltativo, es. "A12345"

    # Sito
    "sito": "https://avvocatofioramontiroma.it",
    "lingua": "it",
}

# Aree di competenza (stesse del sito attuale). Lo slug è l'ancora nella pagina Servizi.
AREE = [
    {
        "slug": "diritto-civile",
        "titolo": "Diritto civile",
        "breve": "Controversie tra privati, contratti, condominio, recupero crediti e tutela dei diritti.",
        "voci": [
            "Contratti: redazione, verifica, inadempimento e risoluzione",
            "Recupero crediti, decreti ingiuntivi e opposizioni",
            "Locazioni, sfratti e questioni condominiali",
            "Diffide e trattative stragiudiziali",
        ],
        "testo": (
            "Assisto privati e piccole attività nelle controversie civili, sia nella fase "
            "stragiudiziale sia davanti al Giudice di Pace e al Tribunale di Roma. "
            "Quando è possibile, cerco prima una soluzione negoziata: costa meno e richiede meno tempo."
        ),
    },
    {
        "slug": "diritto-penale",
        "titolo": "Diritto penale",
        "breve": "Difesa in ogni fase del procedimento, dalle indagini al dibattimento.",
        "voci": [
            "Assistenza in fase di indagini e interrogatori",
            "Difesa in udienza preliminare e dibattimento",
            "Querele, denunce e costituzione di parte civile",
            "Riti alternativi e misure cautelari",
        ],
        "testo": (
            "Seguo la difesa dell'indagato e dell'imputato e l'assistenza della persona offesa. "
            "Nel penale i tempi contano: se avete ricevuto un atto (avviso di garanzia, "
            "decreto, citazione) contattatemi subito, perché alcuni termini sono molto brevi."
        ),
    },
    {
        "slug": "risarcimento-danni",
        "titolo": "Risarcimento del danno",
        "breve": "Sinistri stradali, responsabilità civile, infortuni e responsabilità medica.",
        "voci": [
            "Incidenti stradali e rapporti con le assicurazioni",
            "Infortuni sul lavoro e danno differenziale",
            "Responsabilità medica e sanitaria",
            "Danni da cose in custodia, cadute e insidie stradali",
        ],
        "testo": (
            "Valuto la documentazione, quantifico il danno con il supporto di medici legali e "
            "periti quando serve e seguo la pratica fino alla liquidazione, in via "
            "stragiudiziale o in giudizio."
        ),
    },
    {
        "slug": "diritto-di-famiglia",
        "titolo": "Diritto di famiglia",
        "breve": "Separazioni, divorzi, affidamento dei figli e questioni patrimoniali familiari.",
        "voci": [
            "Separazione e divorzio consensuale o giudiziale",
            "Affidamento e mantenimento dei figli",
            "Modifica delle condizioni già stabilite",
            "Convivenze e unioni civili",
        ],
        "testo": (
            "Nelle questioni familiari cerco soluzioni che reggano nel tempo, soprattutto quando "
            "ci sono figli. Quando è possibile privilegio gli accordi; quando non lo è, "
            "preparo con cura il giudizio."
        ),
    },
    {
        "slug": "successioni",
        "titolo": "Successioni",
        "breve": "Eredità, divisioni, testamenti e tutela dei diritti degli eredi.",
        "voci": [
            "Divisioni ereditarie consensuali e giudiziali",
            "Impugnazione di testamenti",
            "Azione di riduzione e tutela dei legittimari",
            "Accettazione e rinuncia all'eredità",
        ],
        "testo": (
            "Le successioni coinvolgono spesso patrimonio e rapporti familiari insieme. "
            "Ricostruisco la situazione, chiarisco i diritti di ciascuno e lavoro per una "
            "divisione condivisa prima di arrivare in Tribunale."
        ),
    },
]

# Domande frequenti (home)
FAQ = [
    {
        "d": "Quanto costa una consulenza?",
        "r": "Dipende dalla questione e dal lavoro necessario. Prima di iniziare ricevete "
             "sempre un preventivo scritto con le attività previste e il compenso, così "
             "decidete con tutte le informazioni.",
    },
    {
        "d": "Posso chiedere assistenza per un risarcimento?",
        "r": "Sì. Si parte da una valutazione della documentazione (verbali, referti, "
             "fotografie, corrispondenza con l'assicurazione) e si decide insieme se e come "
             "procedere, in via stragiudiziale o in giudizio.",
    },
    {
        "d": "Fate consulenze online?",
        "r": "Sì, per telefono o in videochiamata. I documenti si scambiano via email o PEC. "
             "Per le questioni più complesse può essere utile anche un incontro in studio.",
    },
    {
        "d": "Cosa devo portare al primo appuntamento?",
        "r": "Tutti i documenti che riguardano la vicenda: atti ricevuti, contratti, "
             "lettere, email, referti, fotografie. Se avete ricevuto un atto con una "
             "scadenza, segnalatelo subito al momento del contatto.",
    },
    {
        "d": "Dove si trova lo studio?",
        "r": "In Viale delle Provincie 184, a Roma, nel quartiere Nomentano vicino a Piazza "
             "Bologna. In zona c'è ampia disponibilità di parcheggio.",
    },
]
