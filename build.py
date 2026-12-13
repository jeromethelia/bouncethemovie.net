#!/usr/bin/env python3
"""Builds the Bounce site from content/ into _site/.

    python build.py            # build
    python build.py --serve    # build, then serve at http://localhost:8000

Requires: pip install pyyaml jinja2 markdown pillow
"""
import os, re, shutil, sys, hashlib
import yaml, markdown
from jinja2 import Environment, FileSystemLoader, select_autoescape
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(ROOT, "content")
OUT = os.path.join(ROOT, "_site")
SITE = yaml.safe_load(open(os.path.join(ROOT, "site.yml"), encoding="utf-8"))
# URL prefix when served from a sub-folder (e.g. username.github.io/repo). Empty on the real domain.
BASE = os.environ.get("BASE_PATH", "").rstrip("/")

THUMB_W = 1200   # grid / inline images
FULL_W = 2400    # lightbox / full-screen backgrounds
CACHE = os.path.join(ROOT, ".imgcache")
# Countries named at the end of a festival's `place`; anything else (a US state) counts as the USA.
COUNTRIES = {"Germany", "Norway", "UK", "Indonesia", "Spain", "Brazil", "Canada", "Israel", "Scotland", "France", "Italy"}

env = Environment(loader=FileSystemLoader(os.path.join(ROOT, "templates")),
                  autoescape=select_autoescape(["html"]))


def md(text):
    return markdown.markdown(text or "")


env.filters["md"] = md


def load(name):
    return yaml.safe_load(open(os.path.join(C, name), encoding="utf-8")) or {}


def read_md(path):
    raw = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", raw, re.S)
    if not m:
        raise SystemExit(f"{path}: missing --- front matter ---")
    return yaml.safe_load(m.group(1)) or {}, m.group(2).strip()


def video_embed(url):
    m = re.search(r"vimeo\.com/(?:video/)?(\d+)", url)
    if m:
        return f"https://player.vimeo.com/video/{m.group(1)}?dnt=1"
    m = re.search(r"(?:youtu\.be/|youtube\.com/(?:embed/|watch\?v=))([\w-]{11})", url)
    if m:
        return f"https://www.youtube-nocookie.com/embed/{m.group(1)}?rel=0"
    raise SystemExit(f"Don't know how to embed video: {url}")


def resize(src, dst_stem, width):
    """Resize src to at most `width` px wide, cached by content hash. PNGs with transparency stay PNG."""
    data = open(src, "rb").read()
    h = hashlib.sha1(data).hexdigest()[:16]
    with Image.open(src) as probe:
        keep_png = probe.format == "PNG" and (probe.mode in ("RGBA", "LA") or "transparency" in probe.info)
    ext = ".png" if keep_png else ".jpg"
    cached = os.path.join(CACHE, f"{h}-{width}{ext}")
    if not os.path.exists(cached):
        os.makedirs(CACHE, exist_ok=True)
        im = ImageOps.exif_transpose(Image.open(src))
        im = im.convert("RGBA" if keep_png else "RGB")
        if im.width > width:
            im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        if keep_png:
            im.save(cached, "PNG", optimize=True)
        else:
            im.save(cached, "JPEG", quality=84, progressive=True)
    dst = dst_stem + ext
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy(cached, dst)
    with Image.open(cached) as im:
        return dst, im.size


def image(folder, name):
    if not name:
        return None
    src = os.path.join(C, "images", folder, name)
    if not os.path.exists(src):
        raise SystemExit(f"Missing image: content/images/{folder}/{name}")
    stem = os.path.splitext(name)[0]
    thumb, (w, h) = resize(src, f"{OUT}/img/{folder}/{stem}-{THUMB_W}", THUMB_W)
    full, _ = resize(src, f"{OUT}/img/{folder}/{stem}", FULL_W)
    rel = lambda p: BASE + "/" + os.path.relpath(p, OUT).replace(os.sep, "/")
    return {"thumb": rel(thumb), "full": rel(full), "w": w, "h": h}


def write(path, html):
    path = os.path.join(OUT, path.strip("/"), "index.html") if not path.endswith(".html") else os.path.join(OUT, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(html)


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, "static"), OUT, dirs_exist_ok=True)

    home = load("home.yml")
    sections = home["sections"]
    menu = [{"href": f"{BASE}/#{n['section']}" if n.get("section") else f"{BASE}/{n['page']}/",
             "label": n["label"], "key": n.get("section") or n["page"], "section": n.get("section")}
            for n in SITE["nav"]]
    nav, nav_right = menu[:SITE["nav_left"]], menu[SITE["nav_left"]:]
    logo = image("site", SITE["logo"])
    socials = SITE.get("social", [])
    g = {"site": SITE, "nav": nav, "nav_right": nav_right, "base": BASE, "logo": logo, "socials": socials}

    # ---- home: one scrolling page of sections ----
    for s in sections:
        s["bg"] = image("home", s.get("background"))
        s["img"] = image("home", s.get("image"))
    credits = load("credits.yml")
    write("/", env.get_template("home.html").render(**g, active="home", title=None, sections=sections, credits=credits))

    # ---- press ----
    press = load("press.yml")
    for it in press["stories"]:
        it["img"] = image("news", it["image"])
    press["slides"] = [image("news", n) for n in press.get("slideshow", [])]
    write("/press/", env.get_template("press.html").render(**g, active="press", title="Press", press=press))

    # ---- festivals: the festival run grouped by year, special screenings, tally, awards ----
    fest = load("festivals.yml")
    years = []
    for f in fest["festivals"]:
        f["laurel_img"] = image("laurels", f.get("laurel"))
        y = str(f.get("year") or "")
        if not years or years[-1]["year"] != y:
            years.append({"year": y, "festivals": []})
        years[-1]["festivals"].append(f)
    special = fest.get("special") or []
    us = lambda place: not place or place.split(",")[-1].strip() not in COUNTRIES
    countries = {("USA" if us(f.get("place")) else f["place"].split(",")[-1].strip()) for f in fest["festivals"]}
    tally = {"festivals": len(fest["festivals"]), "countries": len(countries),
             "screenings": sum(int(f.get("screenings") or 1) for f in fest["festivals"] + special)}
    write("/festivals/", env.get_template("festivals.html").render(
        **g, active="festivals", title="Festivals", intro=fest.get("intro"), years=years,
        special=special, awards=fest.get("awards") or [], tally=tally))

    # ---- gallery ----
    imgs = [image("gallery", n) for n in load("gallery.yml")["images"]]
    write("/gallery-1/", env.get_template("gallery.html").render(**g, active="gallery-1", title="Gallery", images=imgs))

    # ---- trailers ----
    vids = load("trailers.yml")["videos"]
    for v in vids:
        v["embed"] = video_embed(v["video"])
    write("/trailers/", env.get_template("trailers.html").render(**g, active="trailers", title="Trailers", videos=vids))

    # ---- contact ----
    meta, body = read_md(os.path.join(C, "pages", "contact.md"))
    write("/contact-horizon/", env.get_template("contact.html").render(
        **g, active="contact-horizon", title=meta["title"], body=md(body), bg=image("contact", meta.get("background"))))

    # ---- old URLs ----
    for old, new in (load("redirects.yml") or {}).items():
        write(f"/{old}/", env.get_template("redirect.html").render(to=f"{BASE}/{new}".rstrip("/") + "/"))

    write("404.html", env.get_template("404.html").render(**g, active=None, title="Not found"))
    if SITE.get("domain") and not BASE:
        open(os.path.join(OUT, "CNAME"), "w").write(SITE["domain"] + "\n")
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    print(f"Built home ({len(sections)} sections), {len(fest['festivals'])} festivals, {len(imgs)} gallery images -> _site/")


if __name__ == "__main__":
    main()
    if "--serve" in sys.argv:
        import http.server, functools
        h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=OUT)
        print("Serving http://localhost:8000")
        http.server.ThreadingHTTPServer(("", 8000), h).serve_forever()
