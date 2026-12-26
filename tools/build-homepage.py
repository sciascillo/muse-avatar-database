#!/usr/bin/env python3
"""Rigenera la homepage del database avatar.

Uso:
    python3 tools/build-homepage.py

Legge avatars/*/avatar.json (escluso _template), crea:
  - index.html        homepage in stile Muse con avatar animati e origine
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
    tags = " ".join(
        f'<span class="tag">{html.escape(t)}</span>' for t in meta.get("tags", [])
    )
    origin_it = origin_text(meta, "it")
    origin_en = origin_text(meta, "en")
    search = html.escape(
        (meta["name"] + " " + " ".join(meta.get("tags", [])) + " "
         + meta.get("tagline_it", "") + " " + meta.get("tagline_en", "") + " "
         + meta.get("description_it", "") + " "
         + meta.get("description_en", "")
         + " " + origin_it + " " + origin_en).lower()
    )
    image = f"{base}/{html.escape(meta.get('image', 'avatar/avatar.webp'))}"
    animated = meta.get("animated_avatar") or (
        meta["animations"][0] if meta.get("animations") else "")
    if animated:
        visual = (
            f'<video class="avatar-animated" src="{base}/{html.escape(animated)}" '
            f'poster="{image}" autoplay muted loop playsinline '
            f'aria-label="Avatar animato {html.escape(meta["name"])}"></video>'
            '<span class="animated-badge" data-it="\u25b6 Animato" '
            'data-en="\u25b6 Animated">\u25b6 Animato</span>'
        )
    else:
        visual = (f'<img class="avatar-animated" src="{image}" '
                  f'alt="Avatar {html.escape(meta["name"])}" loading="lazy">')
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
      <div class="visual">{visual}</div>
      <div class="card-body">
        <div class="card-top">
          <h3>{html.escape(meta.get('emoji', ''))} {html.escape(meta['name'])}</h3>
          <span class="status" data-it="Pronta" data-en="Ready">Pronta</span>
        </div>
        <p class="tagline" data-it="{html.escape(meta.get('tagline_it', ''))}"
           data-en="{html.escape(meta.get('tagline_en', ''))}">{html.escape(meta.get('tagline_it', ''))}</p>
        <p class="origin"><span class="origin-label" data-it="Da dove viene"
           data-en="Origin">Da dove viene</span>
          <span data-it="{html.escape(origin_it)}"
                data-en="{html.escape(origin_en)}">{html.escape(origin_it)}</span></p>
        <div class="tags">{tags}</div>
        <p class="desc" data-it="{html.escape(meta.get('description_it', ''))}"
           data-en="{html.escape(meta.get('description_en', ''))}">{html.escape(meta.get('description_it', ''))}</p>
        {anim_block}
        <div class="actions">
          <a class="download" href="downloads/{slug}.zip" download
             data-it="\u2b07 Scarica avatar" data-en="\u2b07 Download avatar">\u2b07 Scarica avatar</a>
          <a href="{base}/{html.escape(meta.get('script_it', 'system-prompt.it.md'))}">Script IT</a>
          <a href="{base}/{html.escape(meta.get('script_en', 'system-prompt.en.md'))}">Script EN</a>
          <a href="{base}/{html.escape(meta.get('character_card', 'character-card.json'))}"
             data-it="Scheda" data-en="Card">Scheda</a>
        </div>
      </div>
    </article>"""

PAGE = """<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Muse Avatar Database — avatar muse.ai scaricabili</title>
<meta name="description" content="Database di avatar per Muse (muse.ai) e altri modelli AI: avatar animati, origine del personaggio, animazioni e script di carattere scaricabili.">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%F0%9F%97%84%EF%B8%8F%3C/text%3E%3C/svg%3E">
<style>
  :root{--bg:#f7f2e9;--bg2:#fdfaf4;--card:#ffffff;--ink:#211a13;--muted:#7a6f61;
        --line:#eadfce;--accent:#f06449;--accent-dark:#d94f35;--teal:#0f766e;
        --bubble:#fff7ea;--chip:#f3ead9;--shadow:0 18px 45px rgba(90,64,35,.12)}
  *{box-sizing:border-box;margin:0;padding:0}
  body{font-family:ui-rounded,"SF Pro Rounded","Segoe UI",system-ui,-apple-system,Roboto,Helvetica,Arial,sans-serif;
    background:radial-gradient(760px 420px at 88% -8%,rgba(240,100,73,.16),transparent 62%),
    radial-gradient(700px 460px at -12% 18%,rgba(15,118,110,.13),transparent 62%),
    linear-gradient(180deg,var(--bg2),var(--bg));color:var(--ink);min-height:100vh;line-height:1.55}
  .wrap{max-width:1080px;margin:0 auto;padding:0 20px 64px}
  header{display:flex;justify-content:space-between;align-items:center;padding:22px 0;gap:16px;flex-wrap:wrap}
  .brand{display:flex;align-items:center;gap:10px;font-weight:800}
  .brand .dot{width:34px;height:34px;border-radius:50%;display:grid;place-items:center;
    background:linear-gradient(135deg,var(--accent),#ffb340);color:#fff;
    box-shadow:0 8px 20px rgba(240,100,73,.35)}
  .brand small{display:block;color:var(--muted);font-weight:600;font-size:.78rem}
  .ghost{color:var(--ink);text-decoration:none;border:1px solid var(--line);padding:9px 17px;
    border-radius:999px;background:rgba(255,255,255,.75);cursor:pointer;font-family:inherit;font-weight:700}
  .ghost:hover{border-color:var(--accent);color:var(--accent-dark)}
  .hero{text-align:center;padding:38px 0 8px}
  .eyebrow{display:inline-block;background:var(--chip);border:1px solid var(--line);color:var(--teal);
    border-radius:999px;padding:6px 14px;font-size:.78rem;font-weight:800;letter-spacing:.14em;
    text-transform:uppercase;margin-bottom:18px}
  h1{font-size:clamp(2.4rem,8vw,4.4rem);line-height:1.04;font-weight:900;letter-spacing:-.03em}
  .chat-bubble{max-width:680px;margin:26px auto 0;background:var(--bubble);border:1px solid var(--line);
    border-radius:26px 26px 26px 8px;padding:18px 22px;text-align:left;box-shadow:var(--shadow);
    color:#4b4034;font-size:1.05rem}
  .search{max-width:600px;margin:28px auto 10px;display:flex;align-items:center;gap:10px;
    background:#fff;border:1px solid var(--line);border-radius:999px;padding:8px 10px 8px 20px;
    box-shadow:var(--shadow)}
  .search span{color:var(--muted);font-size:1.05rem}
  .search input{flex:1;border:none;outline:none;background:transparent;color:var(--ink);
    font-size:1rem;font-family:inherit;min-width:0}
  .search button{border:none;background:var(--accent);color:#fff;font-family:inherit;font-weight:800;
    border-radius:999px;padding:10px 18px;cursor:pointer}
  .search button:hover{background:var(--accent-dark)}
  .count{text-align:center;color:var(--muted);margin-bottom:30px;font-weight:700}
  .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:24px}
  .card{background:var(--card);border:1px solid var(--line);border-radius:32px;overflow:hidden;
    box-shadow:var(--shadow);display:flex;flex-direction:column;transition:transform .25s,border-color .25s}
  .card:hover{transform:translateY(-4px);border-color:#f2c9a7}
  .visual{position:relative;background:#17130f}
  .avatar-animated{display:block;width:100%;height:300px;object-fit:cover;object-position:center 22%}
  .animated-badge{position:absolute;left:16px;bottom:16px;background:rgba(20,15,10,.72);color:#fff;
    border:1px solid rgba(255,255,255,.35);border-radius:999px;padding:5px 12px;
    font-size:.78rem;font-weight:800}
  .card-body{padding:22px;display:flex;flex-direction:column;gap:13px;flex:1}
  .card-top{display:flex;justify-content:space-between;align-items:center;gap:12px}
  .card h3{font-size:1.55rem;letter-spacing:-.02em}
  .status{background:#e6f4f1;color:var(--teal);border-radius:999px;padding:4px 11px;
    font-size:.75rem;font-weight:800;text-transform:uppercase;letter-spacing:.08em}
  .tagline{color:var(--muted);font-size:.98rem}
  .origin{background:var(--bubble);border:1px solid var(--line);border-radius:18px;
    padding:11px 14px;color:#4b4034;font-size:.93rem}
  .origin-label{display:block;color:var(--accent-dark);font-size:.72rem;font-weight:900;
    letter-spacing:.12em;text-transform:uppercase;margin-bottom:2px}
  .tags{display:flex;gap:6px;flex-wrap:wrap}
  .tag{font-size:.68rem;font-weight:800;text-transform:uppercase;letter-spacing:.09em;
    padding:4px 10px;border-radius:999px;background:var(--chip);color:#6b5b45}
  .desc{color:var(--muted);flex:1}
  details summary{cursor:pointer;color:var(--accent-dark);font-weight:800}
  .videos{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:10px;margin-top:12px}
  .videos figure{text-align:center}
  .videos video{width:100%;border-radius:16px;border:1px solid var(--line);background:#000}
  .videos figcaption{color:var(--muted);font-size:.78rem;margin-top:4px}
  .actions{display:flex;gap:9px;flex-wrap:wrap}
  .actions a{color:var(--ink);text-decoration:none;border:1px solid var(--line);background:#fff;
    padding:10px 17px;border-radius:999px;font-weight:700}
  .actions a:hover{border-color:var(--accent);color:var(--accent-dark)}
  .actions a.download{background:var(--accent);color:#fff;font-weight:900;border-color:var(--accent)}
  .actions a.download:hover{background:var(--accent-dark);color:#fff}
  .empty{text-align:center;color:var(--muted);padding:40px 0;display:none;font-weight:700}
  footer{margin-top:64px;padding-top:26px;border-top:1px solid var(--line);color:var(--muted);
    display:flex;justify-content:space-between;gap:14px;flex-wrap:wrap;font-size:.95rem}
  footer a{color:var(--accent-dark);text-decoration:none;font-weight:700}
  @media (max-width:560px){.avatar-animated{height:250px}}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="brand"><span class="dot">\u2726</span><span>muse-avatar-database<small>Pointless experimental GitHub</small></span></div>
    <div>
      <button class="ghost" id="langToggle" type="button">EN</button>
      <a class="ghost" href="../" data-it="Homepage progetti" data-en="Project homepage">Homepage progetti</a>
    </div>
  </header>

  <section class="hero">
    <div class="eyebrow" data-it="Avatar per Muse \u00b7 muse.ai"
         data-en="Avatars for Muse \u00b7 muse.ai">Avatar per Muse \u00b7 muse.ai</div>
    <h1 data-it="Database Avatar Muse" data-en="Muse Avatar Database">Database Avatar Muse</h1>
    <div class="chat-bubble">
      <p data-it="Ciao! Scegli un avatar animato, scarica il pacchetto e incolla lo script di carattere nel modello che vuoi. Ogni scheda dice anche da che contenuto o gioco viene il personaggio."
         data-en="Hi! Pick an animated avatar, download the package and paste the character script into any model. Every card also says which content or game the character comes from.">
         Ciao! Scegli un avatar animato, scarica il pacchetto e incolla lo script di carattere nel modello che vuoi. Ogni scheda dice anche da che contenuto o gioco viene il personaggio.</p>
    </div>
    <div class="search">
      <span aria-hidden="true">\u2315</span>
      <input id="search" type="search" data-it-ph="Cerca un avatar\u2026 (nome, origine, tag, carattere)"
             data-en-ph="Search an avatar\u2026 (name, origin, tag, character)" placeholder="Cerca un avatar\u2026 (nome, origine, tag, carattere)">
      <button type="button" data-it="Cerca" data-en="Search">Cerca</button>
    </div>
    <p class="count"><span id="count">__COUNT__</span>
      <span data-it="avatar nel database" data-en="avatars in the database">avatar nel database</span></p>
  </section>

  <div class="grid" id="grid">
__CARDS__
  </div>
  <p class="empty" id="empty" data-it="Nessun avatar trovato. Prova un altro nome, tag o carattere."
     data-en="No avatar found. Try another name, tag, or character.">Nessun avatar trovato. Prova un altro nome, tag o carattere.</p>

  <footer>
    <span data-it="Fan work non commerciale. Vedi NOTICE.md per copyright e disclaimer."
          data-en="Non-commercial fan work. See NOTICE.md for copyright and disclaimer.">
          Fan work non commerciale. Vedi NOTICE.md per copyright e disclaimer.</span>
    <span><a href="avatars.json">avatars.json</a> · <a href="NOTICE.md">NOTICE</a></span>
  </footer>
</div>
<script>
(function(){
  var btn=document.getElementById("langToggle"), input=document.getElementById("search");
  function setLang(lang){
    document.documentElement.lang=lang;
    document.querySelectorAll("[data-it]").forEach(function(el){
      el.textContent=el.getAttribute("data-"+lang);
    });
    input.placeholder=input.getAttribute("data-"+lang+"-ph");
    btn.textContent=(lang==="it")?"EN":"IT";
    try{localStorage.setItem("muse-avatar-db-lang",lang);}catch(e){}
  }
  var saved=null; try{saved=localStorage.getItem("muse-avatar-db-lang");}catch(e){}
  if(saved==="en"||saved==="it") setLang(saved);
  btn.addEventListener("click",function(){
    setLang(document.documentElement.lang==="it"?"en":"it");
  });
  if(window.matchMedia&&window.matchMedia("(prefers-reduced-motion: reduce)").matches){
    document.querySelectorAll("video.avatar-animated").forEach(function(v){
      v.removeAttribute("autoplay"); v.pause();
    });
  }
  var cards=[].slice.call(document.querySelectorAll(".card"));
  input.addEventListener("input",function(){
    var q=input.value.trim().toLowerCase(), visible=0;
    cards.forEach(function(c){
      var show=!q||c.getAttribute("data-search").indexOf(q)>-1;
      c.style.display=show?"":"none"; if(show)visible++;
    });
    document.getElementById("count").textContent=visible;
    document.getElementById("empty").style.display=visible?"none":"block";
  });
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
    page = PAGE.replace("__COUNT__", str(len(avatars))).replace(
        "__CARDS__", "\n".join(card(m) for m in avatars))
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    print(f"index.html generata con {len(avatars)} avatar; avatars.json aggiornato")


if __name__ == "__main__":
    main()
