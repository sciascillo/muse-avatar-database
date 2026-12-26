#!/usr/bin/env python3
"""Rigenera la homepage del database avatar.

Uso:
    python3 tools/build-homepage.py

Legge avatars/*/avatar.json (escluso _template), crea:
  - index.html        homepage con tutti gli avatar scaricabili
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


def card(meta):
    slug = html.escape(meta["slug"])
    base = f"avatars/{meta['_dir']}"
    tags = " ".join(
        f'<span class="tag">{html.escape(t)}</span>' for t in meta.get("tags", [])
    )
    search = html.escape(
        (meta["name"] + " " + " ".join(meta.get("tags", [])) + " "
         + meta.get("tagline_it", "") + " " + meta.get("tagline_en", "") + " "
         + meta.get("description_it", "") + " "
         + meta.get("description_en", "")).lower()
    )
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
      <div class="card-head">
        <img src="{base}/{html.escape(meta.get('image', 'avatar/avatar.webp'))}"
             alt="Avatar {html.escape(meta['name'])}" loading="lazy">
        <div>
          <h3>{html.escape(meta.get('emoji', ''))} {html.escape(meta['name'])}</h3>
          <p class="tagline" data-it="{html.escape(meta.get('tagline_it', ''))}"
             data-en="{html.escape(meta.get('tagline_en', ''))}">{html.escape(meta.get('tagline_it', ''))}</p>
          <div class="tags">{tags}</div>
        </div>
      </div>
      <p class="desc" data-it="{html.escape(meta.get('description_it', ''))}"
         data-en="{html.escape(meta.get('description_en', ''))}">{html.escape(meta.get('description_it', ''))}</p>
      {anim_block}
      <div class="actions">
        <a class="download" href="downloads/{slug}.zip" download
           data-it="⬇ Scarica avatar" data-en="⬇ Download avatar">⬇ Scarica avatar</a>
        <a href="{base}/{html.escape(meta.get('script_it', 'system-prompt.it.md'))}">Script IT</a>
        <a href="{base}/{html.escape(meta.get('script_en', 'system-prompt.en.md'))}">Script EN</a>
        <a href="{base}/{html.escape(meta.get('character_card', 'character-card.json'))}"
           data-it="Scheda" data-en="Card">Scheda</a>
      </div>
    </article>"""


PAGE = """<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Muse Avatar Database — avatar muse.ai scaricabili</title>
<meta name="description" content="Database di avatar per Muse (muse.ai) e altri modelli AI: immagine, animazioni e script di carattere scaricabili.">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%F0%9F%97%84%EF%B8%8F%3C/text%3E%3C/svg%3E">
<style>
  :root{--bg:#0d0f1a;--bg2:#141830;--card:#191d38;--edge:#2a2f57;--text:#f2f0e9;
        --muted:#a9acc4;--accent:#ffb340;--accent2:#ff5d73;--teal:#37d6c2}
  *{box-sizing:border-box;margin:0;padding:0}
  body{font-family:"Segoe UI",system-ui,-apple-system,Roboto,Helvetica,Arial,sans-serif;
    background:radial-gradient(900px 500px at 85% -10%,rgba(155,123,255,.25),transparent 60%),
    radial-gradient(800px 500px at -10% 20%,rgba(55,214,194,.16),transparent 60%),
    linear-gradient(180deg,var(--bg),var(--bg2));color:var(--text);min-height:100vh;line-height:1.55}
  .wrap{max-width:1080px;margin:0 auto;padding:0 20px 64px}
  header{display:flex;justify-content:space-between;align-items:center;padding:22px 0;gap:16px;flex-wrap:wrap}
  .brand{font-weight:800;letter-spacing:.04em}.brand span{color:var(--accent)}
  .ghost{color:var(--text);text-decoration:none;border:1px solid var(--edge);padding:8px 16px;
    border-radius:999px;background:rgba(255,255,255,.03);cursor:pointer;font-family:inherit}
  .ghost:hover{border-color:var(--accent)}
  .hero{text-align:center;padding:48px 0 10px}
  .eyebrow{text-transform:uppercase;letter-spacing:.3em;font-size:.78rem;color:var(--teal);font-weight:700;margin-bottom:16px}
  h1{font-size:clamp(2.4rem,8vw,4.6rem);line-height:1.05;font-weight:900;
    background:linear-gradient(92deg,#fff 10%,var(--accent) 55%,var(--accent2) 95%);
    -webkit-background-clip:text;background-clip:text;color:transparent}
  .hero p{max-width:680px;margin:20px auto 0;color:var(--muted);font-size:1.1rem}
  .search{max-width:560px;margin:32px auto 8px;display:flex;gap:10px}
  .search input{flex:1;padding:13px 18px;border-radius:999px;border:1px solid var(--edge);
    background:rgba(255,255,255,.04);color:var(--text);font-size:1rem;font-family:inherit}
  .search input:focus{outline:2px solid var(--accent);outline-offset:2px}
  .count{text-align:center;color:var(--muted);margin-bottom:28px}
  .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:22px}
  .card{background:linear-gradient(180deg,rgba(255,255,255,.045),rgba(255,255,255,.015));
    border:1px solid var(--edge);border-radius:20px;padding:22px;display:flex;flex-direction:column;gap:14px;
    transition:transform .25s,border-color .25s}
  .card:hover{transform:translateY(-4px);border-color:var(--accent)}
  .card-head{display:flex;gap:16px;align-items:center}
  .card-head img{width:92px;height:92px;object-fit:cover;border-radius:18px;border:1px solid var(--edge);background:#fff}
  .card h3{font-size:1.4rem}
  .tagline{color:var(--muted);font-size:.95rem}
  .tags{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
  .tag{font-size:.68rem;font-weight:700;text-transform:uppercase;letter-spacing:.1em;
    padding:3px 9px;border-radius:999px;background:rgba(55,214,194,.12);color:var(--teal);
    border:1px solid rgba(55,214,194,.4)}
  .desc{color:var(--muted);flex:1}
  details summary{cursor:pointer;color:var(--accent);font-weight:700}
  .videos{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:10px;margin-top:12px}
  .videos figure{text-align:center}
  .videos video{width:100%;border-radius:12px;border:1px solid var(--edge);background:#000}
  .videos figcaption{color:var(--muted);font-size:.78rem;margin-top:4px}
  .actions{display:flex;gap:10px;flex-wrap:wrap}
  .actions a{color:var(--text);text-decoration:none;border:1px solid var(--edge);
    padding:10px 18px;border-radius:999px}
  .actions a:hover{border-color:var(--teal)}
  .actions a.download{background:linear-gradient(92deg,var(--accent),var(--accent2));
    color:#1a1206;font-weight:800;border:none}
  .empty{text-align:center;color:var(--muted);padding:40px 0;display:none}
  footer{margin-top:64px;padding-top:26px;border-top:1px solid var(--edge);color:var(--muted);
    display:flex;justify-content:space-between;gap:14px;flex-wrap:wrap;font-size:.95rem}
  footer a{color:var(--accent);text-decoration:none}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="brand">muse<span>-</span>avatar<span>-</span>database</div>
    <div>
      <button class="ghost" id="langToggle" type="button">EN</button>
      <a class="ghost" href="../" data-it="Homepage progetti" data-en="Project homepage">Homepage progetti</a>
    </div>
  </header>

  <section class="hero">
    <div class="eyebrow">Pointless experimental GitHub</div>
    <h1 data-it="Database Avatar Muse" data-en="Muse Avatar Database">Database Avatar Muse</h1>
    <p data-it="Avatar per Muse (muse.ai) e altri modelli AI, scaricabili gratis: immagine, animazioni e script di carattere da incollare nel modello che vuoi. Progetti totalmente inutili e poco intuitivi che funzionano quando vogliono loro."
       data-en="Avatars for Muse (muse.ai) and other AI models, free to download: image, animations and a character script to paste into any model. Totally useless, unintuitive projects that work whenever they feel like it.">
       Avatar per Muse (muse.ai) e altri modelli AI, scaricabili gratis: immagine, animazioni e script di carattere da incollare nel modello che vuoi. Progetti totalmente inutili e poco intuitivi che funzionano quando vogliono loro.</p>
    <div class="search">
      <input id="search" type="search" data-it-ph="Cerca un avatar… (nome, tag, carattere)"
             data-en-ph="Search an avatar… (name, tag, character)" placeholder="Cerca un avatar… (nome, tag, carattere)">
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
