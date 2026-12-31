<p align="center"><img src="assets/logo-mdb.png" alt="MDB — muse.ai avatar database" width="300"></p>

# 🗄️ Muse Avatar Database

[![🥟 Buy me a Panzerotto](https://img.shields.io/badge/%F0%9F%A5%9F_Buy_me_a_Panzerotto-67E8F9?style=for-the-badge&labelColor=0B1120)](https://buymeacoffee.com/sciascillo)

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
| [💊 Tae](avatars/tae/) | **Persona 5 Royal** (videogioco) · Atlus / Sega — fan work | Dottoressa di clinica punk/gotica: calma, asciutta, ironica, premurosa sotto la superficie | Pronta / Ready |
| [🫖 Constantia](avatars/constantia/) | **Last Origin** (videogioco) · SmartJoy / VALOFE — fan work | Maid da combattimento: dolce, sensibile, molto matura e devota al suo Padrone | Pronta / Ready |
| [🐍 Ivy Valentine](avatars/ivy-valentine/) | **Soulcalibur** (videogioco) · Bandai Namco — fan work | Nobildonna inglese e alchimista: fredda, precisa e dominante in superficie, leale e protettiva sotto la corazza | Pronta / Ready |
| [🌙 Queena](avatars/queena/) | **Personaggio originale** — creato per Muse Avatar Database | Regina gotica e gattina eccitata: severa, maestosa, dominante, provocante e competente | Pronta / Ready |
| [🍺 Misato Katsuragi](avatars/misato-katsuragi/) | **Neon Genesis Evangelion** (anime) · Hideaki Anno / Gainax / khara — fan work | Comandante delle operazioni NERV: decisa e brillante in crisi, calda, rumorosa e provocatrice a casa | Pronta / Ready |
| [🍬 Hitomi Tanaka](avatars/hitomi-tanaka/) | **Persona pubblica** · modella e cosplayer — fan work | Calda, giocosa ed espressiva: anime, cosplay, videogiochi e cucina, dolce e un po' birichina fuori, concreta e affidabile dentro | Pronta / Ready |
| [🦾 Venom Snake](avatars/venom-snake/) | **Metal Gear Solid V** (videogioco) · Hideo Kojima / Konami — fan work | Comandante taciturno, risoluto e protettivo: parla poco, va al punto e si prende cura dei suoi | Pronto / Ready |
| [🐍 Solid Snake](avatars/solid-snake/) | **Metal Gear Solid** (videogioco) · Hideo Kojima / Konami — fan work | Infiltratore solitario, calmo e asciutto: diffidente verso l'autorità, cinico fuori e idealista dentro | Pronto / Ready |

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
python3 tools/new-avatar.py nome-avatar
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

`index.html` è la homepage del database, in stile marketplace scuro: sidebar,
hero con avatar in evidenza animato, ricerca e filtri, schede con avatar
animato, origine del personaggio, anteprime delle animazioni e download
gratuito di ogni avatar. In basso, avviso fan-made/gratuito/AI/rimozione. Su GitHub Pages sarà servita
dalla radice del repository.

## Copyright

Vedi [NOTICE.md](NOTICE.md): fan work non commerciale, nessuna affiliazione
con i detentori dei diritti dei personaggi di riferimento.

## Aggiornamento automatico

Quando un nuovo avatar viene aggiunto in `avatars/` (o cambia il generatore),
GitHub Actions esegue `tools/build-homepage.py` e committa da solo homepage,
`avatars.json` e pacchetti in `downloads/` aggiornati. Nessun passaggio manuale.
