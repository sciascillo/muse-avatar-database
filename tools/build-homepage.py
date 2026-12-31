#!/usr/bin/env python3
"""Rigenera la homepage del database avatar.

Uso:
    python3 tools/build-homepage.py

Legge avatars/*/avatar.json (escluso _template), crea:
  - index.html        homepage marketplace scura con avatar animati e origine
  - avatars.json      indice del database
  - downloads/<slug>.zip  pacchetto scaricabile di ogni avatar
"""
import html
import json
import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
AVATARS = ROOT / "avatars"
DOWNLOADS = ROOT / "downloads"


def load_avatars():
    items = []
    for meta_path in sorted(AVATARS.glob("*/avatar.json")):
        if meta_path.parent.name.startswith("_"):
            continue
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        meta["_dir"] = meta_path.parent.name
        items.append(meta)
    return items


def make_zip(meta):
    DOWNLOADS.mkdir(exist_ok=True)
    src = AVATARS / meta["_dir"]
    out = DOWNLOADS / f"{meta['slug']}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(src.rglob("*")):
            if p.is_file() and p.name != ".gitkeep":
                z.write(p, f"{meta['slug']}/{p.relative_to(src).as_posix()}")
    return out


def origin_text(meta, lang):
    """Testo origine personaggio: opera/contenuto, tipo, creatore, nota."""
    o = meta.get("origin") or {}
    work = (o.get("work") or "").strip()
    creator = (o.get("creator") or "").strip()
    typ = (o.get(f"type_{lang}") or "").strip()
    note = (o.get(f"note_{lang}") or "").strip()
    if not work and not creator:
        return ("Personaggio originale" if lang == "it"
                else "Original character")
    parts = []
    if work:
        parts.append(work + (f" ({typ.lower()})" if typ else ""))
    if creator:
        parts.append(creator)
    text = " \u00b7 ".join(parts)
    if note:
        text += f" \u2014 {note}"
    return text


def card(meta):
    slug = html.escape(meta["slug"])
    base = f"avatars/{meta['_dir']}"
    origin_it = origin_text(meta, "it")
    origin_en = origin_text(meta, "en")
    search = html.escape(
        (meta["name"] + " " + " ".join(meta.get("tags", [])) + " "
         + meta.get("tagline_it", "") + " " + meta.get("tagline_en", "")
         + " " + origin_it + " " + origin_en).lower()
    )
    image = f"{base}/{html.escape(meta.get('image', 'avatar/avatar.webp'))}"
    animated = meta.get("animated_avatar") or (
        meta["animations"][0] if meta.get("animations") else "")
    if animated:
        visual = (
            f'<video src="{base}/{html.escape(animated)}" poster="{image}" '
            f'autoplay muted loop playsinline '
            f'aria-label="Avatar animato {html.escape(meta["name"])}"></video>'
            '<span class="animated-badge" data-it="\u25b6 Animato" '
            'data-en="\u25b6 Animated">\u25b6 Animato</span>'
        )
    else:
        visual = f'<img src="{image}" alt="Avatar {html.escape(meta["name"])}" loading="lazy">'
    style = (meta.get("tags") or ["avatar"])[0].upper()
    style_cls = "style-tag anime" if "anime" in meta.get("tags", []) else "style-tag"
    videos = "\n".join(
        f'<figure><video src="{base}/{html.escape(a)}" muted loop playsinline '
        f'preload="metadata" controls></video>'
        f'<figcaption>{html.escape(pathlib.Path(a).stem)}</figcaption></figure>'
        for a in meta.get("animations", [])
    )
    anim_block = (
        f'<details><summary data-it="Animazioni ({len(meta.get("animations", []))})" '
        f'data-en="Animations ({len(meta.get("animations", []))})">'
        f'Animazioni ({len(meta.get("animations", []))})</summary>'
        f'<div class="videos">{videos}</div></details>'
        if meta.get("animations") else ""
    )
    return f"""
        <article class="card" data-search="{search}">
          <div class="card-visual">
            {visual}
            <span class="{style_cls}">{html.escape(style)}</span>
            <span class="card-icons"><span>\u2661</span><span>\u25cd</span></span>
          </div>
          <div class="card-body">
            <div class="card-title"><h3>{html.escape(meta.get('emoji', ''))} {html.escape(meta['name'])} \u00b7 v{html.escape(str(meta.get('version', '1.0')))}</h3><span class="stars">\u2605\u2605\u2605\u2605\u2605</span></div>
            <p class="by" data-it="{html.escape(meta.get('tagline_it', ''))}"
               data-en="{html.escape(meta.get('tagline_en', ''))}">{html.escape(meta.get('tagline_it', ''))}</p>
            <p class="origin"><b data-it="Da dove viene" data-en="Origin">Da dove viene</b>
              <span data-it="{html.escape(origin_it)}"
                    data-en="{html.escape(origin_en)}">{html.escape(origin_it)}</span></p>
            {anim_block}
            <a class="preview" href="downloads/{slug}.zip" download
               data-it="Gratis \u00b7 Scarica avatar" data-en="Free \u00b7 Download avatar">Gratis \u00b7 Scarica avatar</a>
            <p class="by" style="text-align:center">
              <a href="{base}/{html.escape(meta.get('script_it', 'system-prompt.it.md'))}">Script IT</a> \u00b7
              <a href="{base}/{html.escape(meta.get('script_en', 'system-prompt.en.md'))}">Script EN</a> \u00b7
              <a href="{base}/{html.escape(meta.get('character_card', 'character-card.json'))}"
                 data-it="Scheda" data-en="Card">Scheda</a></p>
          </div>
        </article>"""


def ghost_card():
    return """
        <article class="card ghost" data-search="slot libero nuovo avatar">
          <div class="ghost-visual">\uff0b</div>
          <div class="card-body">
            <div class="card-title"><h3 data-it="Slot libero" data-en="Open slot">Slot libero</h3><span class="stars">\u2606\u2606\u2606\u2606\u2606</span></div>
            <p class="by" data-it="Il prossimo avatar del database va qui"
               data-en="The next database avatar goes here">Il prossimo avatar del database va qui</p>
            <p class="origin"><b data-it="Da dove viene" data-en="Origin">Da dove viene</b>
              <span data-it="Da dichiarare: contenuto/gioco e creatore"
                    data-en="To declare: content/game and creator">Da dichiarare: contenuto/gioco e creatore</span></p>
            <a class="preview" href="avatars/_template/"
               data-it="Aggiungi avatar" data-en="Add avatar">Aggiungi avatar</a>
          </div>
        </article>"""

PAGE = """<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Muse Avatar Database — avatar muse.ai scaricabili</title>
<link rel="icon" type="image/png" href="assets/favicon.png">
<link rel="shortcut icon" href="assets/favicon.ico">
<meta name="description" content="Database marketplace di avatar per Muse (muse.ai): avatar animati scaricabili gratis, script di carattere e origine del personaggio. Progetto fan-made.">
<style>
  :root{--bg:#070b14;--panel:#0b1120;--panel2:#0e1628;--line:#1c2942;--line2:#2a3c5f;
        --text:#eef2fa;--muted:#93a3bd;--cyan:#67e8f9;--violet:#c4b5fd;--pink:#f0abfc}
  *{box-sizing:border-box;margin:0;padding:0}
  body{font-family:Inter,"Segoe UI",system-ui,-apple-system,Roboto,Helvetica,Arial,sans-serif;
    background:radial-gradient(900px 500px at 85% -10%,rgba(103,232,249,.10),transparent 60%),
    radial-gradient(800px 520px at 0% 110%,rgba(192,132,252,.10),transparent 60%),var(--bg);
    color:var(--text);min-height:100vh}
  a{color:inherit;text-decoration:none}
  .layout{display:grid;grid-template-columns:218px 1fr;min-height:100vh}
  /* Sidebar */
  aside{border-right:1px solid var(--line);background:rgba(9,14,26,.75);padding:18px 14px;
    display:flex;flex-direction:column;gap:6px;position:sticky;top:0;height:100vh}
  .logo{display:block;padding:2px 4px 18px}
  .logo img{width:100%;max-width:188px;border-radius:14px;display:block}
  .logo small{display:block;color:var(--muted);font-weight:700;font-size:.8rem;margin-top:7px}
  .logo .spark{color:var(--cyan);font-size:1.35rem;text-shadow:0 0 14px rgba(103,232,249,.8)}
  .nav a{display:flex;align-items:center;gap:11px;padding:10px 12px;border-radius:9px;
    color:var(--muted);font-size:.93rem;font-weight:600}
  .nav a:hover{color:var(--text);background:rgba(255,255,255,.04)}
  .nav a.active{color:var(--text);background:linear-gradient(90deg,rgba(103,232,249,.14),rgba(196,181,253,.10));
    border:1px solid var(--line2)}
  .side-note{margin-top:auto;border:1px solid var(--line);border-radius:12px;padding:13px;
    color:var(--muted);font-size:.82rem;background:var(--panel)}
  .side-note b{color:var(--text)}
  /* Main */
  main{min-width:0}
  .topbar{display:flex;align-items:center;gap:22px;padding:14px 28px;border-bottom:1px solid var(--line);
    position:sticky;top:0;background:rgba(7,11,20,.86);backdrop-filter:blur(12px);z-index:5}
  .top-search{flex:0 1 430px;display:flex;align-items:center;gap:9px;background:var(--panel2);
    border:1px solid var(--line2);border-radius:9px;padding:9px 13px;color:var(--muted)}
  .top-search input{flex:1;background:transparent;border:none;outline:none;color:var(--text);
    font-family:inherit;font-size:.92rem;min-width:0}
  .top-links{margin-left:auto;display:flex;align-items:center;gap:24px;color:var(--muted);
    font-size:.92rem;font-weight:600;white-space:nowrap}
  .top-links a:hover{color:var(--text)}
  .studio{display:flex;align-items:center;gap:8px;border:1px solid var(--line2);border-radius:9px;
    padding:6px 12px 6px 7px;color:var(--text);background:var(--panel2)}
  .studio img{width:24px;height:24px;border-radius:50%;object-fit:cover}
  .content{padding:20px 28px 56px;max-width:1320px;margin:0 auto}
  .chips{display:flex;gap:9px;flex-wrap:wrap;margin-bottom:22px}
  .chip{border:1px solid var(--line2);background:rgba(255,255,255,.02);color:var(--muted);
    border-radius:8px;padding:7px 15px;font-family:inherit;font-size:.88rem;font-weight:600;cursor:pointer}
  .chip:hover{color:var(--text)}
  .chip.active{color:var(--text);border-color:#7dd3fc;background:rgba(103,232,249,.10);
    box-shadow:inset 0 0 0 1px rgba(103,232,249,.25)}
  /* Hero */
  .hero{position:relative;overflow:hidden;border:1px solid var(--line2);border-radius:16px;
    background:linear-gradient(100deg,#0d1526 30%,#131c33 62%,#1b1430);
    display:grid;grid-template-columns:1.15fr .85fr;min-height:342px;margin-bottom:34px;
    box-shadow:0 24px 60px rgba(0,0,0,.45)}
  .hero-copy{padding:44px 46px;display:flex;flex-direction:column;justify-content:center;gap:18px;z-index:2}
  .hero h1{font-size:clamp(2.3rem,4.6vw,3.7rem);line-height:1.04;font-weight:900;letter-spacing:-.02em}
  .hero p{color:var(--muted);font-size:1.05rem;max-width:470px}
  .hero-actions{display:flex;gap:12px;flex-wrap:wrap;margin-top:6px}
  .btn{border-radius:9px;padding:12px 20px;font-weight:800;font-size:.94rem;border:1px solid var(--line2);
    background:rgba(255,255,255,.04);color:var(--text);cursor:pointer;font-family:inherit}
  .btn.primary{background:linear-gradient(92deg,#a5f3fc,#ddd6fe 55%,#f5d0fe);color:#111827;border:none;
    box-shadow:0 10px 28px rgba(165,243,252,.25)}
  .btn:hover{filter:brightness(1.08)}
  .hero-visual{position:relative;min-height:342px}
  .hero-visual video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 18%}
  .hero-visual::before{content:"";position:absolute;inset:0;z-index:1;
    background:linear-gradient(90deg,#101a2e 0%,transparent 34%),
    linear-gradient(0deg,rgba(7,11,20,.55),transparent 42%)}
  .featured-tag{position:absolute;right:16px;bottom:16px;z-index:2;background:rgba(10,15,28,.72);
    border:1px solid var(--line2);border-radius:7px;padding:6px 11px;font-size:.72rem;font-weight:800;
    letter-spacing:.1em;color:#dbeafe;backdrop-filter:blur(8px)}
  /* Section + cards */
  .section-head{display:flex;align-items:center;justify-content:space-between;gap:16px;margin-bottom:18px;flex-wrap:wrap}
  .section-head h2{font-size:1.45rem;letter-spacing:-.01em}
  .section-tools{display:flex;gap:10px}
  .tool{border:1px solid var(--line2);background:var(--panel);color:var(--muted);border-radius:8px;
    padding:8px 13px;font-size:.87rem;font-weight:600}
  .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(262px,1fr));gap:20px}
  .card{border:1px solid var(--line);border-radius:14px;overflow:hidden;background:var(--panel);
    transition:transform .22s,border-color .22s,box-shadow .22s}
  .card:hover{transform:translateY(-4px);border-color:var(--line2);
    box-shadow:0 20px 44px rgba(0,0,0,.45),0 0 0 1px rgba(103,232,249,.12)}
  .card-visual{position:relative;aspect-ratio:1/.92;background:#0a0f1c}
  .card-visual video,.card-visual img{width:100%;height:100%;object-fit:cover;object-position:center 18%;display:block}
  .style-tag{position:absolute;top:12px;left:12px;background:rgba(10,15,28,.72);border:1px solid var(--line2);
    color:#e0e7ff;border-radius:6px;padding:4px 9px;font-size:.68rem;font-weight:800;letter-spacing:.12em}
  .style-tag.anime{color:var(--pink);border-color:rgba(240,171,252,.45)}
  .card-icons{position:absolute;top:12px;right:12px;display:flex;flex-direction:column;gap:8px}
  .card-icons span{width:32px;height:32px;display:grid;place-items:center;border-radius:8px;
    background:rgba(10,15,28,.66);border:1px solid var(--line2);color:#dbeafe;font-size:.9rem}
  .animated-badge{position:absolute;left:12px;bottom:12px;background:rgba(10,15,28,.72);
    border:1px solid rgba(103,232,249,.45);color:var(--cyan);border-radius:999px;
    padding:4px 10px;font-size:.72rem;font-weight:800}
  .card-body{padding:15px 16px 16px;display:flex;flex-direction:column;gap:7px}
  .card-title{display:flex;justify-content:space-between;align-items:baseline;gap:10px}
  .card-title h3{font-size:1.06rem}
  .stars{color:#fbbf24;font-size:.82rem;letter-spacing:.08em;white-space:nowrap}
  .by{color:var(--muted);font-size:.86rem}
  .origin{color:#b9c6de;font-size:.86rem;background:rgba(103,232,249,.06);
    border:1px solid rgba(103,232,249,.16);border-radius:9px;padding:8px 10px}
  .origin b{color:var(--cyan);font-size:.68rem;letter-spacing:.11em;text-transform:uppercase;display:block}
  .preview{margin-top:7px;text-align:center;border:1px solid var(--line2);border-radius:9px;
    padding:11px;background:rgba(255,255,255,.035);font-weight:700;font-size:.92rem}
  .preview:hover{border-color:var(--cyan);color:var(--cyan)}
  details{margin:4px 0 10px}
  summary{cursor:pointer;color:#93c5fd;font-size:.86rem;font-weight:700}
  .videos{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:10px}
  .videos figure{margin:0}
  .videos video{width:100%;aspect-ratio:1;object-fit:cover;border-radius:10px;display:block;background:#0b1224}
  .videos figcaption{color:var(--muted);font-size:.68rem;text-align:center;margin-top:3px;
    white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .card.ghost{border-style:dashed;display:flex;flex-direction:column}
  .ghost-visual{aspect-ratio:1/.92;display:grid;place-items:center;color:#415273;font-size:3rem;
    background:radial-gradient(300px 200px at 50% 40%,rgba(103,232,249,.07),transparent 70%)}
  .empty{display:none;text-align:center;color:var(--muted);padding:44px 0;font-weight:700}
  footer{margin-top:46px;padding-top:22px;border-top:1px solid var(--line);color:var(--muted);
    display:flex;justify-content:space-between;gap:14px;flex-wrap:wrap;font-size:.9rem}
  footer a{color:var(--cyan)}
  .disclaimer{margin-top:46px;border:1px solid rgba(240,171,252,.35);border-radius:14px;
    background:linear-gradient(100deg,rgba(103,232,249,.07),rgba(240,171,252,.07));
    padding:22px 24px;color:#c7d2e6;line-height:1.65}
  .disclaimer h3{color:var(--text);font-size:1.05rem;margin-bottom:8px}
  .disclaimer a{color:var(--cyan);font-weight:700}
  @media (max-width:900px){
    .layout{grid-template-columns:1fr}aside{display:none}
    .hero{grid-template-columns:1fr}.hero-visual{min-height:300px;order:-1}
    .top-links a:not(.studio){display:none}.content{padding:18px 16px 48px}
    .topbar{padding:12px 16px}
  }
</style>
</head>
<body>
<div class="layout">
  <aside>
    <a class="logo" href="https://github.com/sciascillo/muse-avatar-database" title="Repository GitHub del database"><img src="assets/logo-mdb.png" alt="MDB — muse.ai avatar database"><small>GitHub ↗</small></a>
    <nav class="nav">
      <a class="active" href="#">▦ Marketplace</a>
      <a href="#trending">↗ Trending</a>
      <a href="#">⚒ Custom Lab</a>
      <a href="#">▤ Collections</a>
      <a href="#">♡ Saved</a>
      <a href="#">⚙ Settings</a>
    </nav>
    <div class="side-note"><b>Fan-made e gratuito</b><br>
      Avatar scaricabili per Muse (muse.ai), fatti dai fan per i fan.</div>
  </aside>

  <main>
    <div class="topbar">
      <label class="top-search">⌕
        <input id="search" type="search" data-it-ph="Cerca avatar, origine, stili…"
               data-en-ph="Search avatars, origins, styles…" placeholder="Cerca avatar, origine, stili…">
      </label>
      <button class="chip" id="langToggle" type="button" style="margin-left:auto">EN</button>
    </div>

    <div class="content">
      <div class="chips" id="chips">
        <button class="chip active" data-filter="">Featured</button>
        <button class="chip" data-filter="realistic">Realistic</button>
        <button class="chip" data-filter="cyberpunk">Cyberpunk</button>
        <button class="chip" data-filter="fantasy">Fantasy</button>
        <button class="chip" data-filter="anime">Anime</button>
        <button class="chip" data-filter="business">Business</button>
        <button class="chip" data-filter="metaverse">Metaverse</button>
      </div>

      <section class="hero">
        <div class="hero-copy">
          <h1>MEET YOUR<br>DIGITAL MUSE</h1>
          <p data-it="Scopri, personalizza e scarica avatar animati per Muse (muse.ai): immagine, animazioni e script di carattere, con l'origine di ogni personaggio."
             data-en="Discover, customize and download animated avatars for Muse (muse.ai): image, animations and character scripts, with every character's origin.">Scopri, personalizza e scarica avatar animati per Muse (muse.ai): immagine, animazioni e script di carattere, con l'origine di ogni personaggio.</p>
          <div class="hero-actions">
            <a class="btn primary" href="#trending" data-it="[ Vedi gli avatar ]" data-en="[ View avatars ]">[ Vedi gli avatar ]</a>
            <a class="btn" href="avatars/_template/" data-it="[ Crea un avatar ]" data-en="[ Generate Custom Avatar ]">[ Crea un avatar ]</a>
          </div>
        </div>
        <div class="hero-visual">
          <video id="heroVideo" src="__FEATURED_VIDEO__" poster="__FEATURED_IMAGE__" autoplay muted loop playsinline
                 aria-label="Avatar animato in evidenza"></video>
          <span class="featured-tag" id="heroTag">✦ FEATURED AVATAR · __FEATURED_LABEL__</span>
        </div>
      </section>

      <div class="section-head" id="trending">
        <h2>Trending Avatars</h2>
        <div class="section-tools">
          <span class="tool">⇅ Sort: Popular⌄</span>
          <span class="tool">⧩ Filter: All Styles⌄</span>
        </div>
      </div>

      <div class="grid" id="grid">
__CARDS__
      </div>
      <p class="empty" id="empty" data-it="Nessun avatar trovato. Diagnosi: cerca altro." data-en="No avatar found. Diagnosis: search something else.">Nessun avatar trovato. Diagnosi: cerca altro.</p>

      <section class="disclaimer">
        <h3 data-it="Progetto fan-made, gratuito e senza affiliazione" data-en="Fan-made, free and unaffiliated project">Progetto fan-made, gratuito e senza affiliazione</h3>
        <p>Tutto ciò che vedi in questo database è stato <b>fatto dai fan, per i fan,
        ed è completamente gratuito</b>: nessun avatar è in vendita e non c'è alcuno
        scopo commerciale. Non siamo affiliati né approvati da Atlus, Sega o dai
        detentori dei diritti dei personaggi citati, che restano dei rispettivi proprietari.</p>
        <p style="margin-top:10px">Per lo sviluppo del sito, dei pacchetti e degli script
        è stata usata l'<b>intelligenza artificiale</b> (Muse), con supervisione umana.</p>
        <p style="margin-top:10px">Se sei un detentore di diritti, o rappresenti un
        personaggio presente nel database, e vuoi che venga rimosso,
        <a href="https://github.com/sciascillo/muse-avatar-database/issues">contattami su GitHub</a>
        oppure tramite il mio profilo <a href="https://github.com/sciascillo">github.com/sciascillo</a>:
        lo rimuoverò senza discussioni.</p>
      </section>

      <footer>
        <span data-it="Fan work non commerciale e gratuito." data-en="Non-commercial, free fan work.">Fan work non commerciale e gratuito.</span>
        <span><a href="avatars.json">avatars.json</a> ·
              <a href="NOTICE.md">NOTICE</a> ·
              <a href="https://github.com/sciascillo/muse-avatar-database">GitHub</a></span>
      <span><a href="https://buymeacoffee.com/sciascillo" target="_blank" rel="noopener" style="display:inline-block;padding:8px 14px;background:linear-gradient(90deg,#67e8f9,#c4b5fd);color:#071018;font-family:Inter,system-ui,sans-serif;font-size:13px;font-weight:700;border:1px solid #67e8f9;border-radius:9px;box-shadow:0 4px 18px rgba(103,232,249,.18);text-decoration:none">🥟 Buy me a Panzerotto</a></span></footer>
    </div>
  </main>
</div>
<script>
(function(){
  var btn=document.getElementById("langToggle");
  function setLang(lang){
    document.documentElement.lang=lang;
    document.querySelectorAll("[data-it]").forEach(function(el){
      el.textContent=el.getAttribute("data-"+lang);
    });
    var inp=document.getElementById("search");
    inp.placeholder=inp.getAttribute("data-"+lang+"-ph");
    btn.textContent=(lang==="it")?"EN":"IT";
    try{localStorage.setItem("muse-avatar-db-lang",lang);}catch(e){}
  }
  var saved=null; try{saved=localStorage.getItem("muse-avatar-db-lang");}catch(e){}
  if(saved==="en"||saved==="it") setLang(saved);
  btn.addEventListener("click",function(){
    setLang(document.documentElement.lang==="it"?"en":"it");
  });
  var featuredAvatars=__FEATURED_JSON__;
  if(featuredAvatars.length>1){
    var pick=featuredAvatars[Math.floor(Math.random()*featuredAvatars.length)];
    var hero=document.getElementById("heroVideo");
    hero.poster=pick.image;
    hero.src=pick.video;
    hero.setAttribute("aria-label","Avatar animato "+pick.name);
    document.getElementById("heroTag").textContent=
      "\u2726 FEATURED AVATAR \u00b7 "+pick.label;
    hero.load();
    var pr=hero.play(); if(pr&&pr.catch) pr.catch(function(){});
  }
  document.querySelectorAll("details").forEach(function(d){
    d.addEventListener("toggle",function(){
      if(d.open){
        document.querySelectorAll("details[open]").forEach(function(o){
          if(o!==d) o.open=false;
        });
      }
    });
  });
  var input=document.getElementById("search"),
      cards=[].slice.call(document.querySelectorAll(".card")),
      chips=[].slice.call(document.querySelectorAll(".chip")),
      filter="";
  function apply(){
    var q=input.value.trim().toLowerCase(), visible=0;
    cards.forEach(function(c){
      var hay=c.getAttribute("data-search");
      var show=(!q||hay.indexOf(q)>-1)&&(!filter||hay.indexOf(filter)>-1);
      c.style.display=show?"":"none"; if(show)visible++;
    });
    document.getElementById("empty").style.display=visible?"none":"block";
  }
  input.addEventListener("input",apply);
  chips.forEach(function(ch){
    ch.addEventListener("click",function(){
      chips.forEach(function(c){c.classList.remove("active");});
      ch.classList.add("active"); filter=ch.getAttribute("data-filter"); apply();
    });
  });
  if(window.matchMedia&&window.matchMedia("(prefers-reduced-motion: reduce)").matches){
    document.querySelectorAll("video").forEach(function(v){
      v.removeAttribute("autoplay"); v.pause();
    });
  }
})();
</script>
</body>
</html>
"""


def main():
    avatars = load_avatars()
    for meta in avatars:
        out = make_zip(meta)
        print(f"download: downloads/{out.name} ({out.stat().st_size // 1024} KB)")
    index = [
        {k: v for k, v in m.items() if not k.startswith("_")}
        | {"path": f"avatars/{m['_dir']}", "download": f"downloads/{m['slug']}.zip"}
        for m in avatars
    ]
    (ROOT / "avatars.json").write_text(
        json.dumps({"database": "muse-avatar-database", "avatars": index},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    avatars.sort(key=lambda m: (m.get("slug") != "tae", m.get("name", "")))
    cards = [card(m) for m in avatars]
    featured = avatars[0] if avatars else {}
    f_base = f"avatars/{featured.get('_dir', '')}"
    f_video = (f"{f_base}/{featured.get('animated_avatar', '')}"
               if featured.get("animated_avatar") else "")
    f_image = f"{f_base}/{featured.get('image', 'avatar/avatar.webp')}"
    f_origin = featured.get("origin") or {}
    f_label = (featured.get("name", "Avatar").upper()
               + (f" \u00b7 {f_origin['work'].upper()}" if f_origin.get("work") else ""))
    featured_json = json.dumps([
        {
            "name": m.get("name", "Avatar"),
            "label": (m.get("name", "Avatar").upper()
                      + (f" \u00b7 {(m.get('origin') or {})['work'].upper()}"
                         if (m.get("origin") or {}).get("work") else "")),
            "video": (f"avatars/{m['_dir']}/{m['animated_avatar']}"
                      if m.get("animated_avatar") else ""),
            "image": f"avatars/{m['_dir']}/{m.get('image', 'avatar/avatar.webp')}",
        }
        for m in avatars if m.get("animated_avatar")
    ], ensure_ascii=False)
    page = (PAGE.replace("__FEATURED_JSON__", featured_json)
            .replace("__FEATURED_VIDEO__", f_video)
            .replace("__FEATURED_IMAGE__", f_image)
            .replace("__FEATURED_LABEL__", f_label)
            .replace("__CARDS__", "\n".join(cards)))
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    print(f"index.html generata con {len(avatars)} avatar; avatars.json aggiornato")


if __name__ == "__main__":
    main()
