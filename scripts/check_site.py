"""Check built pages, including every local link, asset, and fragment."""

from html.parser import HTMLParser
import json
from urllib.parse import unquote, urljoin, urlsplit
import xml.etree.ElementTree as ET
from build_site import OUTPUT, ROUTES, NEW_PAGES


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.references = []
        self.canonical = None
        self.refresh = None
        self.structured = False
        self.data = []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical = attrs.get("href")
        if tag == "meta" and attrs.get("http-equiv") == "refresh":
            self.refresh = attrs["content"]
        for name in ("href", "src", "poster"):
            if attrs.get(name):
                self.references.append(attrs[name])
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.structured = True
            self.data = []

    def handle_data(self, data):
        if self.structured:
            self.data.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self.structured:
            json.loads("".join(self.data))
            self.structured = False


def check():
    pages = {path: Page(path) for path in OUTPUT.rglob("*.html")}
    errors = []
    for path, page in pages.items():
        source_url = "https://qadeercoffee.co/" + path.relative_to(OUTPUT).as_posix()
        for reference in page.references:
            url = urlsplit(urljoin(source_url, reference))
            if url.scheme not in ("http", "https") or url.netloc != "qadeercoffee.co":
                continue
            destination = OUTPUT / unquote(url.path).lstrip("/")
            if destination.is_dir():
                destination /= "index.html"
            if not destination.is_file():
                errors.append(f"{path.relative_to(OUTPUT)}: missing {reference}")
            elif url.fragment and destination in pages and unquote(url.fragment) not in pages[destination].ids:
                errors.append(f"{path.relative_to(OUTPUT)}: missing fragment {reference}")

    routes = {**ROUTES, **NEW_PAGES}
    for legacy, route in routes.items():
        target = OUTPUT / route.strip("/") / "index.html"
        expected = "https://qadeercoffee.co" + route
        assert pages[target].canonical == expected, f"Incorrect canonical for {route}"
        if legacy in NEW_PAGES:
            assert not (OUTPUT / legacy).exists()
            continue
        assert pages[OUTPUT / legacy].canonical == expected
        assert pages[OUTPUT / legacy].refresh == "0;url=" + route

    locations = {node.text for node in ET.parse(OUTPUT / "sitemap.xml").findall(".//{*}loc")}
    expected = {"https://qadeercoffee.co/"} | {"https://qadeercoffee.co" + route for route in routes.values()}
    assert locations == expected, "Sitemap must contain exactly the canonical public pages"
    assert pages[OUTPUT / "index.html"].canonical == "https://qadeercoffee.co/"
    if errors:
        raise AssertionError("\n".join(errors))
    print(f"Checked {len(pages)} HTML files: links, assets, fragments, structured data, canonical URLs, and sitemap.")


if __name__ == "__main__":
    check()
