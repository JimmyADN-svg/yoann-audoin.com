"""Construit le site dans _site/ : copie les fichiers, crée les versions web
et les vignettes des photos, et écrit data/photos.json.

Règles de rangement (voir LISEZMOI.md) :
- photos/comedien/ : une photo = un fichier.
- photos/tournage/<AAAA-MM>_<film>/ : un dossier par film (même principe que modèle ; une vidéo .mp4
  dans le dossier s'affiche en bandeau, _affiche.jpg = son image d'attente). Une photo posée
  directement dans photos/tournage/ va dans « Autres tournages », en bas de page.
  photos/tournage/_ouverture.mp4 (+ _ouverture.jpg) : vidéo en boucle tout en haut de la page.
- _cadrage.txt : recadrage des vignettes, une ligne par photo, « nom.jpg 50% 20% » (le 2e % = hauteur : 0% haut, 100% bas).
- _credit.txt : une ligne par personne, « Réalisé par X | lien Instagram » (le lien est facultatif).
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


def propre(stem, *retirer):
    """Nom de fichier lisible : enlève les répétitions (yoann-audoin, date, nom du projet) du nom d'origine."""
    t = slug(stem)
    for r in ("yoann-audoin", "yoann-a", "yoann") + retirer:
        if r:
            t = re.sub(rf"(^|-){re.escape(r)}(?=-|$)", "", t)
    t = re.sub(r"-+", "-", t).strip("-")
    return re.sub(r"^\d{4}-\d{2}(-|$)", "", t)


def render(src, rel, nom=None, alt="", zoom=None):
    """nom : nom du fichier en ligne (référencement), ex. « yoann-audoin-scar-03 » ; alt : description de la photo pour Google."""
    base = os.path.splitext(rel)[0]
    parts = [slug(p) for p in base.split("/")]
    if nom:
        parts[-1] = slug(nom)
    rel_out = "/".join(parts) + ".jpg"
    web, th = os.path.join(OUT, "photos", rel_out), os.path.join(OUT, "thumbs", rel_out)
    im = Image.open(src)
    if im.format == "JPEG":
        im.draft("RGB", (WEB * 2, WEB * 2))
    im = ImageOps.exif_transpose(im).convert("RGB")
    for path, size, q in ((web, WEB, 86), (th, THUMB, 78)):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        c = im.copy()
        if zoom and path == th:  # _cadrage.txt « x% y% x1.1 » : vignette un peu zoomée (la photo ouverte reste entière)
            px, py, z = zoom
            W, H = c.size
            l, t = (W - W / z) * px / 100, (H - H / z) * py / 100
            c = c.crop((round(l), round(t), round(l + W / z), round(t + H / z)))
        c.thumbnail((size, size), Image.LANCZOS)
        c.save(path, "JPEG", quality=q, progressive=True)
    w, h = im.size
    r = {"src": "photos/" + rel_out, "thumb": "thumbs/" + rel_out, "w": w, "h": h}
    if alt:
        r["alt"] = alt
    return r


def files_in(d):
    return [f for f in os.listdir(d) if f.lower().endswith(IMG) and not f.startswith((".", "_"))]


def videos_in(d):
    return [f for f in os.listdir(d) if f.lower().endswith(".mp4") and not f.startswith((".", "_"))]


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
    # Anti-cache : chaque modif du CSS/JS change son adresse (?v=...), les téléphones prennent la nouvelle version tout de suite
    import hashlib
    for f in ("assets/css/site.css", "assets/js/site.js"):
        h = hashlib.md5(open(os.path.join(OUT, f), "rb").read()).hexdigest()[:8]
        for page in os.listdir(OUT):
            if page.endswith(".html"):
                fp = os.path.join(OUT, page)
                t = open(fp, encoding="utf-8").read()
                open(fp, "w", encoding="utf-8").write(t.replace(f'"{f}"', f'"{f}?v={h}"'))

    P = os.path.join(ROOT, "photos")
    data = {"comedien": [], "tournage": [], "modele": [], "tournage_projets": []}
    d = os.path.join(P, "comedien")
    if os.path.isdir(d):
        nomc = lambda f: "yoann-audoin-comedien-" + "-".join(re.match(r"(\d{4})[-_](\d+)", f).groups()) if re.match(r"\d{4}[-_]\d+", f) else "yoann-audoin-comedien-" + propre(os.path.splitext(f)[0])
        data["comedien"] = [render(os.path.join(d, f), f"comedien/{f}", nomc(f), "Yoann Audoin, acteur – photo de comédien")
                            for f in order(files_in(d))]

    def projets(cat):
        md = os.path.join(P, cat)
        if not os.path.isdir(md):
            return []
        out = []
        projs = [p for p in os.listdir(md) if os.path.isdir(os.path.join(md, p))]
        listed = [l.strip() for l in read(os.path.join(md, "_ordre.txt")).splitlines() if l.strip() in projs]
        for proj in order([p for p in projs if p not in listed]) + listed:
            pd = os.path.join(md, proj)
            titre = read(os.path.join(pd, "_titre.txt")) or re.sub(r"^\d{4}-\d{2}_?", "", proj).replace("-", " ").strip().capitalize()
            items, pairs = [], {}
            base = f"yoann-audoin-{slug(titre)}"
            de = "d’" if re.match(r"[AEIOUYÉÈÊaeiouyéèê«]", titre) and not titre.startswith("«") else "de "
            alt = f"Yoann Audoin sur le tournage {de}{titre}" if cat == "tournage" else f"Yoann Audoin – {titre}, modèle photo"
            pslug = re.sub(r"^\d{4}-\d{2}-?", "", slug(proj))
            nomp = lambda f: f"{base}-" + (propre(os.path.splitext(f)[0], slug(proj), pslug, *[w for w in pslug.split("-") if len(w) > 2 and not w.isdigit()]) or "photo")
            n = 0
            for v in sorted(videos_in(pd)):
                rel = "/".join(slug(x) for x in f"{cat}/{proj}/{os.path.splitext(v)[0]}".split("/")) + ".mp4"
                os.makedirs(os.path.dirname(os.path.join(OUT, "photos", rel)), exist_ok=True)
                shutil.copy2(os.path.join(pd, v), os.path.join(OUT, "photos", rel))
                vid = {"type": "video", "src": "photos/" + rel}
                if os.path.exists(os.path.join(pd, "_affiche.jpg")):
                    vid["affiche"] = render(os.path.join(pd, "_affiche.jpg"), f"{cat}/{proj}/affiche.jpg", f"{base}-affiche")["src"]
                vid["_f"] = v
                items.append(vid)
            cadrage = dict(l.strip().split(" ", 1) for l in read(os.path.join(pd, "_cadrage.txt")).splitlines() if " " in l.strip())
            ordre = [l.strip() for l in read(os.path.join(pd, "_ordre.txt")).splitlines() if l.strip()]
            fichiers = [f for f in ordre if f in files_in(pd)] if ordre else sorted(files_in(pd))
            for f in fichiers:
                m = re.match(r"(.+?)[-_ ](avant|apres|après)\.[^.]+$", f, re.I)
                if m:
                    pairs.setdefault(m.group(1), {})["avant" if m.group(2).lower() == "avant" else "apres"] = f
                    if len(pairs[m.group(1)]) == 2:
                        p = pairs[m.group(1)]
                        n += 1
                        items.append({"type": "avantapres",
                                      "avant": render(os.path.join(pd, p["avant"]), f"{cat}/{proj}/{p['avant']}", nomp(p['avant']), alt + " (avant)"),
                                      "apres": render(os.path.join(pd, p["apres"]), f"{cat}/{proj}/{p['apres']}", nomp(p['apres']), alt + " (après)")})
                else:
                    n += 1
                    zm = re.match(r"([\d.]+)% ([\d.]+)% x([\d.]+)$", cadrage.get(f, "").strip())
                    it = {"type": "photo", **render(os.path.join(pd, f), f"{cat}/{proj}/{f}", nomp(f), alt, tuple(map(float, zm.groups())) if zm else None)}
                    if f in cadrage and not zm:
                        it["pos"] = cadrage[f]
                    items.append(it)
            # une vidéo citée dans _ordre.txt prend sa place parmi les photos
            if any(it.get("_f") in ordre for it in items):
                vids = {it["_f"]: it for it in items if it.get("_f")}
                reste = [it for it in items if not it.get("_f")]
                items = []
                for f in ordre:
                    if f in vids:
                        items.append(vids.pop(f))
                    elif f in fichiers and reste:
                        items.append(reste.pop(0))
                items = list(vids.values()) + items + reste
            for it in items:
                it.pop("_f", None)
            out.append({"titre": titre, "texte": read(os.path.join(pd, "_texte.txt")),
                        "credit": read(os.path.join(pd, "_credit.txt")), "lien": read(os.path.join(pd, "_lien.txt")),
                        "date": date_of(proj), "mosaique": int(read(os.path.join(pd, "_mosaique.txt")) or 0),
                        "colonnes": int(read(os.path.join(pd, "_colonnes.txt")) or 0), "items": items})
        # photos posées directement dans le dossier (sans sous-dossier) : rubrique « Autres »
        loose = order(files_in(md))
        if loose:
            out.append({"titre": "Autres tournages" if cat == "tournage" else "Autres", "texte": "", "credit": "", "lien": "",
                        "date": "", "mosaique": 0, "items": [{"type": "photo", **render(os.path.join(md, f), f"{cat}/{f}", f"yoann-audoin-{cat}-{propre(os.path.splitext(f)[0]) or 'photo'}",
                                                                   "Yoann Audoin sur un tournage" if cat == "tournage" else "Yoann Audoin, modèle photo")} for i, f in enumerate(loose, 1)]})
        return out

    # crédits : une ligne par personne, « Texte | lien » (le lien est facultatif)
    def credits(p):
        lines = [l.strip() for l in p["credit"].splitlines() if l.strip()]
        out = []
        for i, l in enumerate(lines):
            t, _, u = l.partition("|")
            out.append({"texte": t.strip(), "lien": u.strip() or (p["lien"] if len(lines) == 1 else "")})
        p["credits"] = out
        return p

    data["modele"] = projets("modele")
    data["tournage_projets"] = projets("tournage")
    for p in data["modele"] + data["tournage_projets"]:
        credits(p)
    td = os.path.join(P, "tournage")
    if os.path.exists(os.path.join(td, "_ouverture.mp4")):
        os.makedirs(os.path.join(OUT, "photos", "tournage"), exist_ok=True)
        shutil.copy2(os.path.join(td, "_ouverture.mp4"), os.path.join(OUT, "photos", "tournage", "ouverture.mp4"))
        data["tournage_ouverture"] = {"src": "photos/tournage/ouverture.mp4"}
        if os.path.exists(os.path.join(td, "_ouverture.jpg")):
            data["tournage_ouverture"]["affiche"] = render(os.path.join(td, "_ouverture.jpg"), "tournage/ouverture.jpg", "yoann-audoin-tournage-ouverture")["src"]
    data["tournage"] = [{k: v for k, v in it.items() if k != "type"} for p in data["tournage_projets"] for it in p["items"] if it["type"] == "photo"]

    os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
    with open(os.path.join(OUT, "data", "photos.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    n = len(data["comedien"]) + len(data["tournage"]) + sum(len(p["items"]) for p in data["modele"])
    print(f"Site construit dans _site/ ({n} éléments photo)")


if __name__ == "__main__":
    sys.exit(main())
