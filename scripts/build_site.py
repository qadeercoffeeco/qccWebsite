"""Build the GitHub Pages artifact with clean URLs and legacy redirects."""

import html
import json
from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "_site"
NEW_PAGES = {
    "brand-activations.html": "/brand-activations/",
    "private-event-coffee-catering.html": "/private-event-coffee-catering/",
}
ROUTES = {
    "coffee-catering-services.html": "/coffee-catering-services/",
    "wedding-coffee-catering-nj-nyc-pa.html": "/wedding-coffee-catering/",
    "corporate-coffee-catering-nyc-nj-pa.html": "/corporate-coffee-catering/",
    "conference-coffee-catering-trade-shows.html": "/conference-coffee-catering/",
    "privacy-policy.html": "/privacy-policy/",
    "terms-of-service.html": "/terms-of-service/",
}


def redirect_page(target):
    canonical = "https://qadeercoffee.co" + target
    return f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Page moved | Qadeer Coffee Co</title>
    <link rel="canonical" href="{html.escape(canonical, quote=True)}">
    <script>
      window.location.replace({json.dumps(target)} + window.location.search + window.location.hash);
    </script>
    <meta http-equiv="refresh" content="0;url={html.escape(target, quote=True)}">
  </head>
  <body>
    <p>This page has moved. <a href="{html.escape(target, quote=True)}">Continue to Qadeer Coffee Co</a>.</p>
  </body>
</html>
'''


def build():
    expected = set(ROUTES) | set(NEW_PAGES) | {"index.html", "thank-you.html"}
    actual = {path.name for path in ROOT.glob("*.html")}
    if actual != expected:
        raise ValueError(f"Update ROUTES for changed HTML pages: {actual ^ expected}")
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir()

    # Keep the existing form completion endpoint and its conversion tracking.
    for name in ("index.html", "thank-you.html", ".nojekyll", "CNAME"):
        shutil.copy2(ROOT / name, OUTPUT / name)
    for pattern in ("*.js", "*.css", "*.xml", "*.txt"):
        for source in ROOT.glob(pattern):
            shutil.copy2(source, OUTPUT / source.name)
    shutil.copytree(ROOT / "assets", OUTPUT / "assets")

    for source, route in {**ROUTES, **NEW_PAGES}.items():
        destination = OUTPUT / route.strip("/") / "index.html"
        destination.parent.mkdir(parents=True)
        shutil.copy2(ROOT / source, destination)
        if source in ROUTES:
            (OUTPUT / source).write_text(redirect_page(route), encoding="utf-8")
    print(f"Built homepage, {len(ROUTES) + len(NEW_PAGES)} clean routes, legacy redirects, and thank-you endpoint.")


if __name__ == "__main__":
    build()
