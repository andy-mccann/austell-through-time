"""Validate the static journal without modifying the checkout or using the network."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
PAGES = {"index", "share", "lithia", "atlas", "maps", "bell", "tracks", "before-seven"}
SHEETS = {"one", "two", "three", "four", "five"}


def require(condition, message):
    if not condition:
        raise SystemExit(message)


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.links = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name == "id":
                self.ids.add(value)
            if name in {"src", "href"} and value:
                self.links.append(value)


def validate():
    for stem in PAGES:
        require((DIST / (stem + ".html")).is_file(), f"Missing {stem} page")
    docs = {p: Document(p) for p in DIST.rglob("*.html")}
    story = (DIST / "lithia.html").read_text()
    article = json.loads((DIST / "lithia.json").read_text())
    for image, alt, credit in article["images"].values():
        require(f'data-photo="{image}"' in story and alt and credit, f"Check {image}")
    for page in docs:
        html = page.read_text()
        route = "" if page.stem == "index" else page.stem
        require(f'rel="canonical" href="https://austellthroughtime.com/{route}"' in html,
                f"Check canonical on {page.name}")
        require(html.count("<strong>Every place has a story.</strong> These are Austell’s.") == 2,
                f"Check masthead and footer on {page.name}")
        require('href="share.html"' in html and 'mailto:hello@austellthroughtime.com' in html,
                f"Check reader links on {page.name}")
        require("drive.google.com" not in html and "lithia-atlas" not in html, "Check public scope")
    count = 0
    for page, doc in docs.items():
        require("atlas.html" in doc.links, f"Missing Atlas link on {page.name}")
        for link in doc.links:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                require(url.scheme == "https" or link in {"mailto:stories@austellthroughtime.com","mailto:hello@austellthroughtime.com"}, f"Unexpected URL scheme on {page.name}")
                continue
            dest = (page.parent / unquote(url.path)).resolve() if url.path else page
            require(DIST in dest.parents and dest.is_file(), f"{page.name} has broken link {link}")
            if dest in docs and url.fragment:
                fragment = unquote(url.fragment)
                sheet = dest.name == "maps.html" and fragment in SHEETS
                require(sheet or fragment in docs[dest].ids, f"Missing anchor {link}")
            count += 1
    for css in DIST.rglob("*.css"):
        for raw in re.findall(r"url\(([^)]+)\)", css.read_text(encoding="utf-8")):
            name = raw.strip(" '\"")
            if not name.startswith("data:"):
                require((css.parent / name).is_file(), f"Missing CSS asset {name}")
    assets = [s + ".jpg" for s in SHEETS]
    assets += ["atlas/" + name + ".webp" for name in ("jl", "ju", "sanborn", "naip")]
    for name in assets:
        require((DIST / name).stat().st_size > 0, f"Empty map {name}")
    for path in DIST.rglob("*"):
        require(not path.is_symlink(), f"Symlink in deployment folder {path}")
        require(not path.name.startswith("."), f"Hidden path in deployment folder {path}")
        if path.is_file():
            require(0 < path.stat().st_size <= 25 * 1024 * 1024, f"Check file size of {path}")
    search = (DIST / "search-index.js").read_text(encoding="utf-8")
    records = json.loads(search.split("=", 1)[1].strip().rstrip(";"))
    urls = {row["url"] for row in records}
    require({p + ".html" for p in PAGES - {"index"}} <= urls, "Missing search result")
    require(all((DIST / url).is_file() for url in urls), "Broken search result")
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        shutil.copytree(DIST, tmp / "dist")
        shutil.copyfile(ROOT / "build.py", tmp / "build.py")
        shutil.copyfile(ROOT / "atlas-main.html", tmp / "atlas-main.html")
        subprocess.run([sys.executable, "build.py"], cwd=tmp, check=True)
        for page in (tmp / "dist").rglob("*"):
            if page.is_file():
                original = ROOT / page.relative_to(tmp)
                require(original.is_file() and original.read_bytes() == page.read_bytes(),
                        f"Regenerate {page.name} with python3 build.py")
    print(f"Verified {len(docs)} pages, {count} local references and {len(records)} search records.")
    for script in DIST.rglob("*.js"):
        subprocess.run(["node", "--check", str(script)], check=True)
    subprocess.run(["node", str(ROOT / "tests" / "atlas.cjs")], cwd=DIST, check=True)


if __name__ == "__main__":
    validate()
