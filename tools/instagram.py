"""Actu Instagram : récupère les 6 dernières publications de @yoann_audoin
via l'API officielle (Instagram API with Instagram Login) et les écrit dans
_site/data/instagram.json + _site/assets/img/ig/.

- Jeton : variable d'environnement INSTAGRAM_TOKEN (secret GitHub).
- Le jeton est renouvelé à chaque passage (valable 60 jours de plus).
  S'il change et que GH_PAT est fourni, le secret GitHub est mis à jour.
- En cas de panne (pas de jeton, API en erreur), on reprend le flux déjà
  en ligne sur yoann-audoin.com pour ne jamais casser la grille.
"""
import io
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "_site")
API = "https://graph.instagram.com"
FB = "https://graph.facebook.com/v27.0"
IG_ID = os.environ.get("INSTAGRAM_ID", "17841401306009816")  # compte @yoann_audoin (via la Page Facebook « Yoann Audoin »)
EPINGLES = os.path.join(ROOT, "data", "instagram-epingles.txt")
COLLABS = os.path.join(ROOT, "data", "instagram-collabs.txt")  # posts en collab publiés par un autre compte (lien complet), facultatif  # liens de posts à mettre en premier (un par ligne), facultatif
LIVE = "https://yoann-audoin.com"
N = 6


def get(url, raw=False):
    req = urllib.request.Request(url, headers={"User-Agent": "yoann-audoin.com"})
    with urllib.request.urlopen(req, timeout=30) as r:
        b = r.read()
    return b if raw else json.loads(b)


def api(path, **q):
    q["access_token"] = TOKEN
    base = FB if TOKEN.startswith("EA") else API   # jeton Facebook (EA…) ou jeton Instagram (IG…)
    if base == FB and path.startswith("me/"):
        path = IG_ID + path[2:]
    return get(f"{base}/{path}?{urllib.parse.urlencode(q)}")


def views(mid):
    try:
        d = api(f"{mid}/insights", metric="views")
        return d["data"][0]["values"][0]["value"]
    except Exception:
        return None


def image(m):
    url = m.get("thumbnail_url") or m.get("media_url")
    if m.get("media_type") == "CAROUSEL_ALBUM" and not url:
        kids = api(f"{m['id']}/children", fields="media_type,media_url,thumbnail_url").get("data", [])
        if kids:
            url = kids[0].get("thumbnail_url") or kids[0].get("media_url")
    return url


def save(url, name):
    im = Image.open(io.BytesIO(get(url, raw=True))).convert("RGB")
    if im.width > 640:
        im = im.resize((640, round(im.height * 640 / im.width)), Image.LANCZOS)
    rel = f"assets/img/ig/{name}.jpg"
    im.save(os.path.join(OUT, rel), "JPEG", quality=82, progressive=True)
    return rel


def refresh():
    """Renouvelle le jeton ; met à jour le secret GitHub s'il a changé."""
    try:
        d = get(f"{API}/refresh_access_token?grant_type=ig_refresh_token&access_token={TOKEN}")
    except Exception as e:
        print(f"Renouvellement du jeton impossible ({e}) : il sera retenté demain.")
        return
    new = d.get("access_token")
    if new and new != TOKEN:
        if os.environ.get("GH_PAT") and os.environ.get("GITHUB_REPOSITORY"):
            env = dict(os.environ, GH_TOKEN=os.environ["GH_PAT"])
            r = subprocess.run(["gh", "secret", "set", "INSTAGRAM_TOKEN", "-R", os.environ["GITHUB_REPOSITORY"]],
                               input=new, text=True, env=env, capture_output=True)
            print("Jeton renouvelé et secret mis à jour." if r.returncode == 0 else f"Secret non mis à jour : {r.stderr.strip()}")
        else:
            print("ATTENTION : le jeton renouvelé a changé, mais GH_PAT est absent : le secret n'a pas été mis à jour.")
    else:
        print("Jeton renouvelé (inchangé), valable 60 jours.")


def live_fallback():
    """Recopie le flux actuellement en ligne (images comprises)."""
    try:
        d = get(f"{LIVE}/data/instagram.json")
        for p in d.get("posts", []):
            with open(os.path.join(OUT, p["img"]), "wb") as f:
                f.write(get(f"{LIVE}/{p['img']}", raw=True))
        print(f"Flux Instagram repris depuis le site en ligne ({len(d.get('posts', []))} posts).")
        return d
    except Exception as e:
        print(f"Pas de flux Instagram disponible ({e}) : la section affichera le lien vers le profil.")
        return None


def main():
    global TOKEN
    os.makedirs(os.path.join(OUT, "assets", "img", "ig"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
    TOKEN = os.environ.get("INSTAGRAM_TOKEN", "").strip()
    data = None
    if TOKEN:
        try:
            fields = "id,media_type,media_product_type,media_url,thumbnail_url,permalink,timestamp,like_count,comments_count,is_shared_to_feed"
            # posts épinglés (facultatif) : ceux listés dans data/instagram-epingles.txt passent devant
            pins = []
            if os.path.exists(EPINGLES):
                pins = [l.strip().rstrip("/").split("/")[-1] for l in open(EPINGLES, encoding="utf-8") if l.strip() and not l.startswith("#")]
            code = lambda m: m.get("permalink", "").rstrip("/").split("/")[-1]
            page = api("me/media", fields=fields, limit=50)
            media = page.get("data", [])
            for _ in range(20):   # on remonte l'historique tant qu'un post épinglé manque (1 000 posts max)
                if not pins or all(any(code(m) == c for m in media) for c in pins) or not page.get("paging", {}).get("next"):
                    break
                page = get(page["paging"]["next"])
                media += page.get("data", [])
            # reels « d'essai » (montrés seulement aux non-abonnés, absents de la grille du profil) : on les écarte
            for m in media[:15]:
                print(f"  {code(m)}  {m.get('media_product_type')}  dans_la_grille={m.get('is_shared_to_feed')}")
            media = [m for m in media if not (m.get("media_product_type") == "REELS" and m.get("is_shared_to_feed") is False)]
            # collabs : un post publié par un autre compte avec @yoann_audoin en collaborateur n'est pas dans « mes posts » de l'API ;
            # on va le chercher chez l'autre compte (Business Discovery), puis on le range à sa date comme sur le profil
            if os.path.exists(COLLABS):
                for l in open(COLLABS, encoding="utf-8"):
                    l = l.strip()
                    if not l or l.startswith("#"):
                        continue
                    try:
                        parts = l.rstrip("/").split("/")
                        user, c = parts[-3], parts[-1]
                        f = "media.limit(100){id,media_type,media_product_type,media_url,thumbnail_url,permalink,timestamp,like_count,comments_count}"
                        d = api(IG_ID, fields=f"business_discovery.username({user}){{{f}}}")
                        found = [m for m in d["business_discovery"]["media"]["data"] if code(m) == c]
                        if found:
                            media.append(found[0]); print(f"  collab {user}/{c} ajoutée")
                        else:
                            print(f"  collab {user}/{c} introuvable dans les 100 derniers posts de {user}")
                    except Exception as e:
                        print(f"  collab {l} ignorée ({e})")
                media.sort(key=lambda m: m.get("timestamp", ""), reverse=True)
            if pins:
                top = [m for c in pins for m in media if code(m) == c]
                media = top + [m for m in media if m not in top]
            media = media[:N]
            posts = []
            for i, m in enumerate(media, 1):
                url = image(m)
                if not url:
                    continue
                posts.append({
                    "lien": m["permalink"],
                    "date": m.get("timestamp", "")[:10],
                    "type": "video" if m.get("media_type") == "VIDEO" else ("album" if m.get("media_type") == "CAROUSEL_ALBUM" else "photo"),
                    "img": save(url, f"post{i}"),
                    "vues": views(m["id"]),
                    "likes": m.get("like_count"),
                    "coms": m.get("comments_count"),
                })
            data = {"maj": __import__("datetime").date.today().isoformat(), "posts": posts}
            print(f"Flux Instagram à jour ({len(posts)} posts).")
            if not TOKEN.startswith("EA"):
                refresh()   # le jeton de Page Facebook est permanent : rien à renouveler
        except Exception as e:
            print(f"API Instagram en erreur ({e}).")
    else:
        print("INSTAGRAM_TOKEN absent.")
    if data is None and os.path.exists(os.path.join(OUT, "data", "instagram.json")):
        print("Flux Instagram manuel (data/instagram.json du dépôt) conservé.")
        return
    if data is None:
        data = live_fallback()
    if data:
        with open(os.path.join(OUT, "data", "instagram.json"), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"))


TOKEN = ""
if __name__ == "__main__":
    sys.exit(main())
