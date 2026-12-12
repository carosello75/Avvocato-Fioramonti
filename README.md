# Sito – Studio Legale Avv. Lorenzo Fioramonti

Nuova versione di **avvocatofioramontiroma.it** in Python + Flask, che sostituisce WordPress.

- Nessun database e nessun plugin: le pagine pesano 10–20 KB più i font.
- Nessun cookie e nessuna risorsa esterna (font locali, niente Google Fonts, Analytics o chatbot di terzi), quindi non serve il banner cookie.
- I vecchi indirizzi WordPress fanno redirect 301 alle nuove pagine, così non si perde il posizionamento su Google.
- È incluso un assistente virtuale, gratuito in modalità guidata e con AI (Claude) facoltativa.

## Struttura

| File / cartella | Cosa contiene |
|---|---|
| `studio.py` | **Tutti i dati dello studio** (contatti, P.IVA, PEC, aree, FAQ): si modifica solo qui |
| `content/articoli/*.md` | Gli articoli, in Markdown. Per aggiungerne uno basta un nuovo file `.md` |
| `app.py` | Pagine, modulo contatti, redirect, sitemap, sicurezza |
| `assistente.py` | Assistente virtuale |
| `templates/` | HTML delle pagine |
| `static/` | CSS, JavaScript, font, immagini |
| `tools/ottimizza_foto.py` | Migliora e comprime le foto di Lorenzo |
| `tools/disegna_palazzo.py` | Rigenera il disegno del Palazzo di Giustizia |

## Da completare prima della messa online

- [ ] In `studio.py` inserire **P.IVA** e **PEC**, obbligatorie per il professionista (D.Lgs. 70/2003, art. 7). Facoltativo il numero di iscrizione all'albo.
- [ ] Verificare con Lorenzo l'**email ufficiale**. Il vecchio sito ne mostrava due: `lorenzofioramonti@ordineavvocatiroma.org` e `avvfioramonti@gmail.com`.
- [ ] Far rileggere a Lorenzo le **aree di competenza** (`studio.py`) e i **4 articoli**.
- [ ] Inserire le **foto** (vedi sotto).
- [ ] Configurare l'**invio email** del modulo (vedi sotto).

## Foto di Lorenzo

```bash
pip install pillow
python tools/ottimizza_foto.py lorenzo-office-1.png lorenzo-portrait-1.png
```

Lo script crea `static/img/lorenzo-studio.webp` (copertina) e `static/img/lorenzo-ritratto.webp` (sezione "Il mio studio"). Corregge luce, contrasto e dominanti di colore, aggiunge un po' di nitidezza, ritaglia in verticale e comprime le immagini. Finché le foto mancano, al loro posto compaiono la targa dello studio in ottone e il monogramma.

## Prova in locale

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env    # poi compilare i valori
python app.py           # apri http://127.0.0.1:5000
```

## Pubblicazione sull'hosting attuale (cPanel)

L'hosting attuale gira su CloudLinux con cPanel, che di norma include **"Setup Python App"**.

1. **Fare un backup completo** del sito WordPress (WPvivid: database + file) e scaricarlo.
2. cPanel → **Setup Python App** → *Create Application*:
   - Python version: 3.11 o superiore
   - Application root: `fioramonti` (cartella fuori da `public_html`)
   - Application URL: il dominio
   - Application startup file: `passenger_wsgi.py`, entry point: `application`
3. Caricare i file del repository nella cartella `fioramonti`, con File Manager oppure con *Git Version Control* di cPanel collegato a GitHub.
4. Nella pagina dell'app: *Run Pip Install* → `requirements.txt`.
5. Inserire le **variabili d'ambiente** (stesse voci di `.env.example`): `SECRET_KEY`, `SMTP_*` e, se si vuole l'AI, `ANTHROPIC_API_KEY`.
6. **Restart** e verificare il sito.
7. Se tutto funziona, spostare WordPress in una cartella di archivio.

In alternativa il sito gira su Render, Railway o qualsiasi VPS. Il `Procfile` è già pronto: `gunicorn app:app`.

## Modulo contatti

Le richieste arrivano via email tramite SMTP. Conviene usare una casella del dominio creata in cPanel, ad esempio `sito@avvocatofioramontiroma.it`. Il destinatario predefinito è l'email in `studio.py`; si può cambiare con `CONTATTI_DESTINATARIO`.

Il modulo è protetto dallo spam senza cookie e senza captcha: campo nascosto, token firmato, tempo minimo di compilazione e limite di 5 invii all'ora per IP.

## Assistente virtuale

- **Modalità guidata** (predefinita): risponde su servizi, costi, consulenze online e sede con testi preparati, e propone sempre i contatti. È gratuita e nessun dato lascia il server.
- **Modalità AI**: si attiva impostando `ANTHROPIC_API_KEY`. Le istruzioni impediscono pareri sul caso concreto, cifre di compensi, toni promozionali e confronti con altri avvocati. Se l'API non risponde, torna alla modalità guidata. Con l'AI attiva, la privacy policy si aggiorna da sola per indicare il fornitore (Anthropic, USA).

## Redirect dai vecchi indirizzi

| Vecchio | Nuovo |
|---|---|
| `/i-miei-servizi/` | `/servizi` |
| `/blog-2/`, `/blog/` | `/articoli` |
| `/cookie-policy-ue/` | `/cookie-policy` |
| `/avvocato-roma/` | `/` |
| 8 vecchi articoli | accorpati nei 4 nuovi articoli |

Dopo la messa online: Google Search Console → inviare `https://avvocatofioramontiroma.it/sitemap.xml`.

## Consigliato dopo il lancio

- Creare la **scheda Google Business Profile** dello studio: oggi lo studio non compare su Google Maps.
- Iscriversi agli elenchi di avvocati più usati, con indirizzo e telefono identici a quelli del sito.

## Anteprima per il cliente (GitHub Pages)

GitHub Pages pubblica solo file statici, quindi l'anteprima è una versione esportata del sito.
Lì l'assistente funziona in modalità guidata e il modulo contatti è disattivato, con un avviso.

```bash
python tools/esporta_statico.py          # crea la cartella _anteprima/
```

Poi si pubblica il contenuto di `_anteprima/` nel ramo `gh-pages`. Su GitHub, in Settings → Pages,
la sorgente deve essere *Deploy from a branch*, con ramo `gh-pages` e cartella `/ (root)`.
Indirizzo: https://carosello75.github.io/Avvocato-Fioramonti/
