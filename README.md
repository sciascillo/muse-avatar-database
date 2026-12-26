# 🗄️ Muse Avatar Database

**Pointless experimental GitHub** — database di avatar per **Muse (muse.ai)** scaricabili:
immagine avatar, animazioni e script di carattere pronti da inserire in qualsiasi
modello AI (Muse, ChatGPT, Claude, Gemini, SillyTavern, modelli locali).

*A downloadable avatar database for **Muse (muse.ai)** and other AI
models: avatar image, animations and character scripts.*

> Progetti totalmente inutili e poco intuitivi che funzionano quando vogliono
> loro. È un passatempo, nulla di troppo serio.

## Avatar nel database / Avatars in the database

| Avatar | Da dove viene / Origin | Carattere / Character | Stato / Status |
|---|---|---|---|
| [🧪 Amadeus](avatars/amadeus/) | **Steins;Gate 0** (visual novel / anime) · MAGES. / Nitroplus — fan work | Copia digitale di una scienziata geniale: razionale, sarcastica, tsundere e segretamente nerd | Pronta / Ready |
| [💊 Tae](avatars/tae/) | **Persona 5 Royal** (videogioco) · Atlus / Sega — fan work | Dottoressa di clinica punk/gotica: calma, asciutta, ironica, premurosa sotto la superficie | Pronta / Ready |

## Come si usa un avatar / How to use an avatar

Ogni cartella in `avatars/` contiene:

- `system-prompt.it.md` / `system-prompt.en.md` — lo script di sistema da
  incollare nel modello scelto (system prompt, istruzioni personalizzate,
  GPT/Gem/Progetto, o primo messaggio)
- `character-card.json` — scheda Character Card V2 per SillyTavern e simili
- `character.md` — scheda personaggio leggibile
- `soul.md` — versione personalità per Muse
- `avatar/` — immagine avatar
- `animations/` — animazioni MP4 (idle, working, ecc.)

Nota onesta: ogni pacchetto ricrea carattere e aspetto, non memoria né relazione.
Ogni copia riparte da zero con la sua persona.

## Aggiungere un avatar / Adding an avatar

```bash
python3 tools/new-avatar.py nome-avatar "Nome Visualizzato"
```

Crea `avatars/nome-avatar/` dai template in `avatars/_template/`: compila
script, scheda, `avatar.json` (inclusa l'origine del personaggio: contenuto/gioco,
creatore ed eventuale nota fan work) e file avatar, poi rigenera la homepage:

```bash
python3 tools/build-homepage.py
```

Aggiorna `index.html`, `avatars.json` e gli zip in `downloads/`. Aggiungi
anche una riga alla tabella qui sopra.

## Homepage

`index.html` è la homepage del database, in stile Muse: galleria con ricerca,
avatar principale animato su ogni scheda, origine del personaggio, anteprime
delle animazioni e download di ogni avatar. Su GitHub Pages sarà servita
dalla radice del repository.

## Copyright

Vedi [NOTICE.md](NOTICE.md): fan work non commerciale, nessuna affiliazione
con i detentori dei diritti dei personaggi di riferimento.
