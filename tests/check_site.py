import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.has_html = False
        self.headings = 0
        self.stylesheets = []
        self.links = []
        self.in_title = False
        self.title = ""

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.has_html = True
        elif tag == "title":
            self.in_title = True
        elif tag == "h1":
            self.headings += 1
        elif tag == "link" and attrs.get("rel") == "stylesheet":
            self.stylesheets.append(attrs.get("href"))
        elif tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


site = Path(sys.argv[1] if len(sys.argv) > 1 else "_site")
baseurl = "/linux-field-notes/"
errors = []
sources = sorted(Path("reference").rglob("*.md"))
if not sources:
    errors.append("No reference sources found")

for source in [Path("index.md"), *sources]:
    output = site / "index.html" if source == Path("index.md") else site / source.with_suffix("") / "index.html"
    if not output.is_file():
        errors.append(f"{source}: missing generated page")
        continue

    page = Page()
    page.feed(output.read_text(encoding="utf-8"))
    if not page.has_html or baseurl + "assets/css/jekyll-theme-chirpy.css" not in page.stylesheets:
        errors.append(f"{source}: missing Chirpy layout or stylesheet")
    if page.headings != 1:
        errors.append(f"{source}: expected one h1, found {page.headings}")
    if not page.title.strip().split("|")[0].strip():
        errors.append(f"{source}: missing page title")
    for path in ("/", "/presentation/", "/utility/", "/about/"):
        if "https://vikasrajput.github.io" + path not in page.links:
            errors.append(f"{source}: missing portfolio link {path}")

    navigation_paths = ("/", "/about/", "/utility/", "/presentation/")
    navigation_positions = [
        page.links.index("https://vikasrajput.github.io" + path)
        for path in navigation_paths
        if "https://vikasrajput.github.io" + path in page.links
    ]
    if navigation_positions != sorted(navigation_positions):
        errors.append(f"{source}: portfolio navigation is out of order")

    for link in (
        "https://github.com/vikasrajput",
        "https://www.linkedin.com/in/rajputsvikas",
        baseurl + "feed.xml",
    ):
        if link not in page.links:
            errors.append(f"{source}: missing sidebar link {link}")

    for link in page.links:
        path = unquote(urlsplit(link).path)
        if path.startswith(baseurl):
            target = site / path.removeprefix(baseurl)
            if path.endswith("/"):
                target /= "index.html"
            if not target.is_file():
                errors.append(f"{source}: broken link {link}")

for asset in ("assets/css/jekyll-theme-chirpy.css", "assets/js/dist/page.min.js"):
    if not (site / asset).is_file():
        errors.append(f"Missing generated asset: {asset}")

if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)

print(f"Verified {len(sources)} reference pages and their internal links")
