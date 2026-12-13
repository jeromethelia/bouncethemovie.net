# bouncethemovie.net

Static site for *BOUNCE: How the Ball Taught the World to Play*. Content lives in `content/`; `build.py` turns it into the site in `_site/`.
Every push to `main` rebuilds and publishes via GitHub Pages (see `.github/workflows/deploy.yml`).
Rebuilt from the original Squarespace site, keeping its page addresses (`/screenings`, `/gallery-1`, `/trailers`, `/contact-horizon`).

## Where things are

- `content/home.yml` — the homepage, one section per menu item on the left (Home, About, News, Watch).
  Section text is Markdown. Background images are in `content/images/home/`, news images in `content/images/news/`.
- `content/festivals.yml` — the /screenings/ page: festivals grouped by year, then "special" (non-festival) screenings, in the order listed.
- `content/gallery.yml` — gallery images in order (files in `content/images/gallery/`).
- `content/trailers.yml` — YouTube or Vimeo links, with an optional title.
- `content/pages/contact.md` — contact text and background image.
- `content/redirects.yml` — old URLs that should forward to new ones.
- `site.yml` — site title, description, domain, logo, right-hand menu, social links.
- Look and feel: `static/css/site.css`, `templates/`.

Images can be any size; they're resized at build.

## Add a festival

Add an entry to `content/festivals.yml` in the right place:

```yaml
  - year: 2027
    name: Some Film Festival
    place: City, Country
    when: April 12          # optional
    note: Winner, Best Documentary   # optional
```

## Preview locally

```
pip install -r requirements.txt
python build.py --serve     # http://localhost:8000
```
