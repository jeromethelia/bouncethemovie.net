# bouncethemovie.net

Static site for *BOUNCE: How the Ball Taught the World to Play*. Content lives in `content/`; `build.py` turns it into the site in `_site/`.
Every push to `main` rebuilds and publishes via GitHub Pages (see `.github/workflows/deploy.yml`).
Rebuilt from the original Squarespace site, keeping its page addresses (`/screenings`, `/gallery-1`, `/trailers`, `/contact-horizon`).

## Where things are

- `content/home.yml` — the homepage, one section per menu item on the left (Home, About, News, Watch).
  Section text is Markdown. Background images are in `content/images/home/`, news images in `content/images/news/`.
- `content/screenings.yml` — screenings, newest first on the site whatever order they're in here.
  Each one also gets its own page at `/screenings/<url>/`. Images in `content/images/screenings/`.
- `content/gallery.yml` — gallery images in order (files in `content/images/gallery/`).
- `content/trailers.yml` — YouTube or Vimeo links, with an optional title.
- `content/pages/contact.md` — contact text and background image.
- `content/redirects.yml` — old URLs that should forward to new ones.
- `site.yml` — site title, description, domain, logo, right-hand menu, social links.
- Look and feel: `static/css/site.css`, `templates/`.

Images can be any size; they're resized at build.

## Add a screening

```yaml
- title: "Some Film Festival"
  url: 2027/4/12/some-film-festival     # page address under /screenings/
  start: 2027-04-12 19:30               # local time
  end: 2027-04-12 21:00
  image: some-film-festival.jpg         # optional, in content/images/screenings/
  location: "Theater name, City"        # optional
  text: |-
    Q&A with director Jerome Thelia. Tickets [here](https://example.com).
```

## Preview locally

```
pip install -r requirements.txt
python build.py --serve     # http://localhost:8000
```
