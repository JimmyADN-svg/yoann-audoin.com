"""Construit le site dans _site/ : copie les fichiers, crée les versions web
et les vignettes des photos, et écrit data/photos.json.

Règles de rangement (voir LISEZMOI.md) :
- photos/comedien/ et photos/tournage/ : une photo = un fichier.
- photos/modele/<AAAA-MM>_<projet>/ : un dossier par projet,
  avec _titre.txt (titre affiché) et _texte.txt (phrase sous le titre), facultatifs.
  Deux fichiers « xxx-avant » et « xxx-apres » deviennent un curseur avant/après.
- Un nom de fichier qui commence par AAAA-MM ou AAAA (ex. 2026-03_mocap.jpg) est rangé
  à cette date ; à date égale, dans l'ordre des noms. Sans date, la photo passe en premier.
- photos/modele/_ordre.txt : ordre d'affichage des projets (un dossier par ligne).
- Dans un projet : _credit.txt (nom du photographe), _lien.txt (son site ou son Instagram),
  _ordre.txt (photos affichées, dans l'ordre, une par ligne), _mosaique.txt (nombre de colonnes fixe).
"""
import json, os, re, shutil, sys
from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "_site")
EXCLUDE = {"_site", "tools", ".git", ".github", "photos", "LISEZMOI.md"}
IMG = (".jpg", ".jpeg", ".png", ".webp")
WEB, THUMB = 2000, 640


def slug(s):
    s = s.lower()
    for a, b in (("é", "e"), ("è", "e"), ("ê", "e"), ("à", "a"), ("ç", "c"), ("ô", "o"), ("î", "i"), ("û", "u")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "photo"


def date_of(name):
    m = re.match(r"(\d{4})(?:-(\d{2}))?", name)
    return f"{m.group(1)}-{m.group(2) or '00'}" if m else "9999-99"


def order(names):
    # du plus récent au plus ancien ; dans un même mois, dans l'ordre des noms
    return sorted(sorted(names), key=date_of, reverse=True)


def render(src, rel):
    base = os.path.splitext(rel)[0]
    parts = [slug(p) for p in base.split("/")]
    rel_out = "/".join(parts) + ".jpg"
    web, th = os.path.join(OUT, "photos", rel_out), os.path.join(OUT, "thumbs", rel_out)
    im = Image.open(src)
    if im.format == "JPEG":
        im.draft("RGB", (WEB * 2, WEB * 2))
    im = ImageOps.exif_transpose(im).convert("RGB")
    for path, size, q in ((web, WEB, 86), (th, THUMB, 78)):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        c = im.copy()
        c.thumbnail((size, size), Image.LANCZOS)
        c.save(path, "JPEG", quality=q, progressive=True)
    w, h = im.size
    return {"src": "photos/" + rel_out, "thumb": "thumbs/" + rel_out, "w": w, "h": h}


def files_in(d):
    return [f for f in os.listdir(d) if f.lower().endswith(IMG) and not f.startswith(".")]


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        return ""


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    for name in os.listdir(ROOT):
        if name in EXCLUDE or name.startswith("."):
            continue
        s, d = os.path.join(ROOT, name), os.path.join(OUT, name)
        (shutil.copytree if os.path.isdir(s) else shutil.copy2)(s, d)

    P = os.path.join(ROOT, "photos")
    data = {"comedien": [], "tournage": [], "modele": []}
    for cat in ("comedien", "tournage"):
        d = os.path.join(P, cat)
        if os.path.isdir(d):
            data[cat] = [render(os.path.join(d, f), f"{cat}/{f}") for f in order(files_in(d))]

    md = os.path.join(P, "modele")
    if os.path.isdir(md):
        projs = [p for p in os.listdir(md) if os.path.isdir(os.path.join(md, p))]
        listed = [l.strip() for l in read(os.path.join(md, "_ordre.txt")).splitlines() if l.strip() in projs]
        for proj in order([p for p in projs if p not in listed]) + listed:
            pd = os.path.join(md, proj)
            titre = read(os.path.join(pd, "_titre.txt")) or re.sub(r"^\d{4}-\d{2}_?", "", proj).replace("-", " ").strip().capitalize()
            items, pairs = [], {}
            ordre = [l.strip() for l in read(os.path.join(pd, "_ordre.txt")).splitlines() if l.strip()]
            fichiers = [f for f in ordre if f in files_in(pd)] if ordre else sorted(files_in(pd))
            for f in fichiers:
                m = re.match(r"(.+?)[-_ ](avant|apres|après)\.[^.]+$", f, re.I)
                if m:
                    pairs.setdefault(m.group(1), {})["avant" if m.group(2).lower() == "avant" else "apres"] = f
                    if len(pairs[m.group(1)]) == 2:
                        p = pairs[m.group(1)]
                        items.append({"type": "avantapres",
                                      "avant": render(os.path.join(pd, p["avant"]), f"modele/{proj}/{p['avant']}"),
                                      "apres": render(os.path.join(pd, p["apres"]), f"modele/{proj}/{p['apres']}")})
                else:
                    items.append({"type": "photo", **render(os.path.join(pd, f), f"modele/{proj}/{f}")})
            data["modele"].append({"titre": titre, "texte": read(os.path.join(pd, "_texte.txt")),
                                   "credit": read(os.path.join(pd, "_credit.txt")), "lien": read(os.path.join(pd, "_lien.txt")),
                                   "date": date_of(proj), "mosaique": int(read(os.path.join(pd, "_mosaique.txt")) or 0), "items": items})

    os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
    with open(os.path.join(OUT, "data", "photos.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    n = len(data["comedien"]) + len(data["tournage"]) + sum(len(p["items"]) for p in data["modele"])
    print(f"Site construit dans _site/ ({n} éléments photo)")


if __name__ == "__main__":
    sys.exit(main())
