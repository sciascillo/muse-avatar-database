#!/usr/bin/env python3
"""Crea un nuovo avatar nel kit dai template.

Uso:
    python3 tools/new-avatar.py nome-avatar ["Nome Visualizzato"]

Copia avatars/_template/ in avatars/nome-avatar/ sostituendo {{NOME}} con il
nome visualizzato (o con nome-avatar capitalizzato). Gli altri segnaposto
{{...}} vanno compilati a mano: lo script li elenca alla fine.
"""
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "avatars" / "_template"


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    slug = sys.argv[1].strip().lower()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug):
        print(f"Nome cartella non valido: {slug!r} (usa lettere minuscole, numeri e trattini)")
        return 1
    display = sys.argv[2] if len(sys.argv) > 2 else slug.replace("-", " ").title()
    dest = ROOT / "avatars" / slug
    if dest.exists():
        print(f"Esiste già: {dest}")
        return 1
    shutil.copytree(TEMPLATE, dest)
    placeholders = set()
    for path in dest.rglob("*"):
        if path.is_file() and path.suffix in {".md", ".json", ".txt"}:
            text = path.read_text(encoding="utf-8")
            text = (text.replace("{{NOME}}", display)
                    .replace('"slug": "nome-avatar"', f'"slug": "{slug}"')
                    .replace('"slug":"nome-avatar"', f'"slug":"{slug}"'))
            path.write_text(text, encoding="utf-8")
            placeholders.update(re.findall(r"\{\{[A-Z0-9_]+\}\}", text))
    print(f"Avatar creato: avatars/{slug}/ (nome: {display})")
    print("Ora compila:")
    print(f"  1. avatars/{slug}/system-prompt.it.md e system-prompt.en.md")
    print(f"  2. avatars/{slug}/character.md, soul.md, character-card.json")
    print(f"  3. avatar in avatars/{slug}/avatar/, animazioni in avatars/{slug}/animations/")
    print(f"  4. Compila avatars/{slug}/avatar.json (descrizioni, tag, animazioni, origine del personaggio)")
    print("  5. Rigenera la homepage: python3 tools/build-homepage.py")
    print("  6. Aggiungi una riga alla tabella avatar nel README.md principale")
    if placeholders:
        print("Segnaposto da compilare:", ", ".join(sorted(placeholders)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
