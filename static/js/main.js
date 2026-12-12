// Menu: aperto sempre su schermi larghi, a tendina su telefono
(function () {
  const menu = document.querySelector(".menu");
  if (!menu) return;
  const largo = window.matchMedia("(min-width: 960px)");
  const aggiorna = () => { menu.open = largo.matches; };
  aggiorna();
  largo.addEventListener("change", aggiorna);
  menu.querySelectorAll("nav a").forEach((a) =>
    a.addEventListener("click", () => { if (!largo.matches) menu.open = false; })
  );
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && menu.open && !largo.matches) menu.open = false;
  });
})();

// Assistente virtuale
(function () {
  const box = document.querySelector("[data-assistente]");
  if (!box) return;
  const apri = box.querySelector(".assistente__apri");
  const pannello = box.querySelector(".assistente__pannello");
  const chiudi = box.querySelector(".assistente__chiudi");
  const elenco = box.querySelector(".assistente__messaggi");
  const sugg = box.querySelector(".assistente__suggerimenti");
  const form = box.querySelector(".assistente__form");
  const input = form.querySelector("input");
  const storia = [];
  const api = box.dataset.api || "/api/assistente";
  let datiStatici = null;

  // Versione statica (anteprima su GitHub Pages): stesse risposte guidate, calcolate nel browser
  const normalizza = (t) => t.toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9 ]/g, " ");
  async function caricaStatico() {
    if (!datiStatici) datiStatici = await (await fetch(box.dataset.statico)).json();
    return datiStatici;
  }
  async function chiedi(percorso, corpo) {
    if (box.dataset.statico) {
      const d = await caricaStatico();
      if (!corpo) return d.avvio;
      const testo = normalizza(corpo.messaggio);
      const regola = d.regole.find((r) => r.parole.some((p) => testo.includes(p)));
      return regola ? regola.risposta : d.predefinita;
    }
    const r = await fetch(api + percorso, corpo ? {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(corpo),
    } : undefined);
    return r.json();
  }
  let avviato = false;
  let inAttesa = false;

  const urlContatti = {
    tel: box.dataset.tel,
    whatsapp: box.dataset.whatsapp,
    contatti: box.dataset.contatti,
  };

  function aggiungi(testo, ruolo, extra) {
    const div = document.createElement("div");
    div.className = "msg msg--" + ruolo;
    div.textContent = testo;
    if (extra && extra.link && extra.link.length) {
      const riga = document.createElement("div");
      riga.className = "msg__link";
      extra.link.forEach((l) => {
        const a = document.createElement("a");
        a.href = l.url;
        a.textContent = l.testo;
        if (/^https?:/.test(l.url)) { a.target = "_blank"; a.rel = "noopener"; }
        riga.appendChild(a);
      });
      div.appendChild(riga);
    }
    if (extra && extra.contatti && extra.contatti.length) {
      const riga = document.createElement("div");
      riga.className = "msg__contatti";
      extra.contatti.forEach((c) => {
        if (!urlContatti[c.tipo]) return;
        const a = document.createElement("a");
        a.href = urlContatti[c.tipo];
        a.textContent = c.testo;
        if (c.tipo === "whatsapp") { a.target = "_blank"; a.rel = "noopener"; }
        riga.appendChild(a);
      });
      div.appendChild(riga);
    }
    elenco.appendChild(div);
    elenco.scrollTop = elenco.scrollHeight;
    return div;
  }

  function suggerimenti(lista) {
    sugg.innerHTML = "";
    (lista || []).forEach((t) => {
      const b = document.createElement("button");
      b.type = "button";
      b.textContent = t;
      b.addEventListener("click", () => invia(t));
      sugg.appendChild(b);
    });
  }

  async function avvia() {
    if (avviato) return;
    avviato = true;
    try {
      const d = await chiedi("/avvio");
      aggiungi(d.avviso, "avviso");
      aggiungi(d.risposta, "assistente");
      storia.push({ ruolo: "assistente", testo: d.risposta });
      suggerimenti(d.suggerimenti);
    } catch (e) {
      aggiungi("L'assistente non è disponibile in questo momento. Potete contattare direttamente lo studio.", "assistente", { contatti: [{ tipo: "tel", testo: "Chiama lo studio" }, { tipo: "contatti", testo: "Modulo di contatto" }] });
    }
  }

  async function invia(testo) {
    testo = (testo || "").trim();
    if (!testo || inAttesa) return;
    inAttesa = true;
    aggiungi(testo, "utente");
    suggerimenti([]);
    input.value = "";
    const attesa = aggiungi("Sto scrivendo…", "assistente msg--attesa");
    try {
      const d = await chiedi("", { messaggio: testo, storia: storia.slice(-6) });
      attesa.remove();
      aggiungi(d.risposta, "assistente", d);
      storia.push({ ruolo: "utente", testo: testo }, { ruolo: "assistente", testo: d.risposta });
      if (d.suggerimenti) suggerimenti(d.suggerimenti);
    } catch (e) {
      attesa.remove();
      aggiungi("Non riesco a rispondere ora. Contattate direttamente lo studio.", "assistente", { contatti: [{ tipo: "tel", testo: "Chiama lo studio" }] });
    } finally {
      inAttesa = false;
    }
  }

  function apriPannello() {
    pannello.hidden = false;
    apri.setAttribute("aria-expanded", "true");
    avvia();
    input.focus();
  }
  function chiudiPannello() {
    pannello.hidden = true;
    apri.setAttribute("aria-expanded", "false");
    apri.focus();
  }

  apri.addEventListener("click", apriPannello);
  chiudi.addEventListener("click", chiudiPannello);
  pannello.addEventListener("keydown", (e) => { if (e.key === "Escape") chiudiPannello(); });
  form.addEventListener("submit", (e) => { e.preventDefault(); invia(input.value); });
})();
