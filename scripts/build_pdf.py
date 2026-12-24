#!/usr/bin/env python3
"""Build the Synthetic Exercise World PDF and optional GitHub Pages site from the repository's Markdown guides."""

import argparse
import html
import json
import posixpath
import re
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "https://github.com/MISP/Synthetic-Exercise-World-Format"
RAW_IMAGES = "https://raw.githubusercontent.com/MISP/Synthetic-Exercise-World-Format/refs/heads/main/"
MISP_BOOK_REVISION = "b675fdc9e3926490bd104a3280e2344c10269b8f"
MISP_BOOK_SOURCE = f"https://raw.githubusercontent.com/MISP/misp-book/{MISP_BOOK_REVISION}"
MISP_LOGO = "assets/misp-2-verti.png"
PAGES = "https://misp.github.io/Synthetic-Exercise-World-Format/"
RELATIONSHIP_PAGES = (
    "relationships/explorer.html", "relationships/compare.html", "relationships/campaigns.html",
    "relationships/incidents.html", "relationships/reports.html", "relationships/attribution.html", "relationships/sharing.html",
    "relationships/vulnerabilities.html", "relationships/media.html", "relationships/social.html",
    "relationships/posts.html", "relationships/finance.html",
    "relationships/intelligence.html", "relationships/government.html", "relationships/dns.html", "relationships/pivotick.html",
)
PDF_NAME = "synthetic-exercise-world.pdf"
PANDOC_READER = "markdown+gfm_auto_identifiers+autolink_bare_uris-blank_before_header"

# GitHub's HTML thumbnails need native Pandoc image nodes for Typst.
THUMBNAIL = re.compile(
    r'<a href="([^"]+)"><img src="([^"]+)" alt="([^"]*)" width="(\d+)"'
    r'(?: height="(\d+)")?\s*/?></a>'
)
GUIDE_LINK = re.compile(r"\]\((extensions/[^/()\s]+/README\.md)(?:#[^)]*)?\)")


def native_thumbnail(match):
    href, source, alt, width, height = map(lambda value: html.unescape(value or ""), match.groups())
    alt = alt.replace("\\", "\\\\").replace("[", r"\[").replace("]", r"\]")
    dimensions = f"width={float(width) * 25.4 / 96:.2f}mm"
    if height:
        dimensions += f" height={float(height) * 25.4 / 96:.2f}mm"
    return f"[![{alt}](<{source}>){{{dimensions}}}](<{href}>)"


def pandoc(source, from_format, to_format):
    return subprocess.run(
        ["quarto", "pandoc", "--from", from_format, "--to", to_format, "--wrap=none"],
        input=source, text=True, encoding="utf-8", check=True, stdout=subprocess.PIPE,
    ).stdout


def nodes(tree):
    if isinstance(tree, dict):
        if "t" in tree:
            # Some Pandoc nodes are enums with no content.
            yield tree
        for value in tree.values():
            yield from nodes(value)
    elif isinstance(tree, list):
        for item in tree:
            yield from nodes(item)


def prepare_chapters(work, readme, revision, *, resources=None):
    website = resources is not None
    source_root = "README.md"
    rationale = "why-nacre/README.md"
    atlas = "geography/README.md"
    relationships = "relationships/README.md"
    exercise = "misp-exercise/README.md"
    telecom_exercise = "misp-exercise/telecom-defence.md"
    invoice_exercise = "misp-exercise/invoice-investigation.md"
    media_exercise = "misp-exercise/media-review.md"
    acknowledgements = "acknowledgements/README.md"
    available = {path.relative_to(ROOT).as_posix() for path in (ROOT / "extensions").glob("*/README.md")}
    ordered = dict.fromkeys(GUIDE_LINK.findall(readme))
    guides = [*ordered, *sorted(available - ordered.keys())]
    chapters = {
        source_root: "index",
        rationale: "why-nacre",
        atlas: "geographic-atlas",
        relationships: "extension-relationships",
        exercise: "misp-exercise",
        telecom_exercise: "telecom-defence",
        invoice_exercise: "invoice-investigation",
        media_exercise: "media-review",
        **{guide: f'extension-{Path(guide).parent.name}' for guide in guides},
        acknowledgements: "acknowledgements",
    }
    # Keep the existing Pages paths and per-page anchors. The single PDF
    # instead needs a unique identifier for each section across the book.
    if website:
        chapters = {source: source.removesuffix(".md").replace("README", "index") for source in chapters}
    documents = {}
    section_ids = {}
    for source, slug in chapters.items():
        markdown = readme if source == source_root else (ROOT / source).read_text(encoding="utf-8")
        if website and source == atlas:
            markdown += '\n\n<script src="pronunciation.js" defer></script>\n'
        if website and source in guides:
            title, body = markdown.split("\n", 1)
            extension = Path(source).parent.name
            link = f"[Open in Pivotick](../../relationships/pivotick.html?extension={extension})"
            markdown = f"{title}\n\n{link}\n\n{body}"
        document = json.loads(pandoc(THUMBNAIL.sub(native_thumbnail, markdown), PANDOC_READER, "json"))
        headers = [node for node in nodes(document) if node["t"] == "Header"]
        if not headers or headers[0]["c"][0] != 1:
            raise ValueError(f"{source} needs a level-one title")
        for index, header in enumerate(headers):
            attributes = header["c"][1]
            original = attributes[0]
            if not website:
                attributes[0] = slug if index == 0 else f"{slug}-{original}"
            section_ids[source, original] = attributes[0]
        if source == source_root:
            headers[0]["c"][2] = [
                {"t": "Str", "c": "Project"}, {"t": "Space"}, {"t": "Str", "c": "overview"},
            ]
        documents[source] = document

    def resolve(source, target, image):
        if website and target in {PAGES, PAGES + PDF_NAME}:
            return posixpath.relpath(target.removeprefix(PAGES) or "index.html", posixpath.dirname(source))
        if target.startswith(RAW_IMAGES):
            target = "/" + target.removeprefix(RAW_IMAGES)
        url = urlsplit(target)
        if url.scheme or url.netloc:
            return target
        path = unquote(url.path)
        if path.startswith("/"):
            path = path.lstrip("/")
        else:
            path = posixpath.join(posixpath.dirname(source), path) if path else source
        path = posixpath.normpath(path)
        resource = ROOT / path
        if not resource.is_file() or not resource.resolve().is_relative_to(ROOT):
            raise ValueError(f"{source} links to missing repository file {target}")
        if path in chapters:
            identifier = section_ids.get((path, unquote(url.fragment))) if url.fragment else chapters[path]
            if not identifier:
                raise ValueError(f"{source} links to missing section {target}")
            if website:
                page = posixpath.relpath(chapters[path] + ".html", posixpath.dirname(source))
                return url._replace(path=page).geturl()
            return f"#{identifier}"
        # Keep GitHub line references on the revision they describe.
        if website and path in resources and not url.fragment:
            return url._replace(path=posixpath.relpath(path, posixpath.dirname(source))).geturl()
        if image:
            destination = work / path
            destination.parent.mkdir(parents=True, exist_ok=True)
            if not destination.exists():
                shutil.copyfile(resource, destination)
            return posixpath.relpath(path, posixpath.dirname(source)) if website else path
        if path in RELATIONSHIP_PAGES or path.startswith("geography/pronunciation/"):
            return PAGES + url._replace(path=path).geturl()
        fragment = f"#{url.fragment}" if url.fragment else ""
        query = f"?{url.query}" if url.query else ""
        return f"{REPOSITORY}/blob/{quote(revision, safe='')}/{quote(path, safe='/')}{query}{fragment}"

    for source, slug in chapters.items():
        document = documents[source]
        for node in nodes(document):
            kind = node["t"]
            if kind in {"Image", "Link"}:
                target = node["c"][2]
                target[0] = resolve(source, target[0], image=kind == "Image")
            elif not website and kind == "RawInline" and node["c"] in (
                ["html", "<br>"], ["html", "<br/>"], ["html", "<br />"],
            ):
                node["t"] = "Space"
                del node["c"]
        chapter = work / f"{slug}.qmd"
        chapter.parent.mkdir(parents=True, exist_ok=True)
        chapter.write_text(
            pandoc(json.dumps(document), "json", "markdown"), encoding="utf-8",
        )
    introduction = [source_root, rationale, atlas, exercise, telecom_exercise, invoice_exercise, media_exercise]
    return [
        *[f"{chapters[source]}.qmd" for source in introduction],
        {"part": "World extensions", "chapters": [
            f"{chapters[guide]}.qmd" for guide in [relationships, *guides]
        ]},
        f"{chapters[acknowledgements]}.qmd",
    ]


def stage_assets(work, assets):
    print(f"Loading the MISP Book template at {MISP_BOOK_REVISION[:7]}", flush=True)
    for asset in assets:
        destination = work / asset
        destination.parent.mkdir(parents=True, exist_ok=True)
        with urlopen(f"{MISP_BOOK_SOURCE}/{asset}", timeout=30) as response:
            destination.write_bytes(response.read())


def stage_template(work, generated):
    fonts = [
        "SourceSans3-Regular.otf", "SourceSans3-Semibold.otf", "SourceSans3-Bold.otf",
        "SourceSans3-It.otf", "SourceCodePro-Regular.otf", "SourceCodePro-Semibold.otf",
        "source-sans-LICENSE.md", "source-code-pro-LICENSE.md",
    ]
    assets = [
        MISP_LOGO, "assets/pdf/misp-book.typ",
        "assets/pdf/typst-show.typ", "assets/pdf/pdf-layout.lua",
        *(f"assets/pdf/fonts/{font}" for font in fonts),
    ]
    stage_assets(work, assets)

    # Reuse the layout, palette, logo and fonts. Give the running text and cover
    # link this book's identity.
    template = work / "assets/pdf/misp-book.typ"
    text = template.read_text(encoding="utf-8")
    for old, new in {
        "MISP USER GUIDE": "SYNTHETIC EXERCISE WORLD",
        "MISP Intelligence Sharing Platform": f"Synthetic Exercise World · Generated {generated}",
        "USER DOCUMENTATION": "WORLD DOCUMENTATION",
        'link("https://www.misp-project.org")[www.misp-project.org]':
            f'link("{REPOSITORY}")[Synthetic Exercise World on GitHub]',
    }.items():
        if old not in text:
            raise ValueError(f"The pinned MISP Book template lacks {old!r}")
        text = text.replace(old, new)
    template.write_text(text, encoding="utf-8")


def build_site(work, readme, revision, title, subtitle, pdf, generated):
    # Include standalone viewers and downloadable data as well as embedded images.
    patterns = [
        "images/*", "extensions/**/*.svg", "extensions/**/*.json", "clusters/*.json",
        "galaxies/*.json", "misp-exercise/examples/*", "misp-exercise/figures/*",
        "geography/pronunciation.js", "geography/pronunciation/*.mp3",
        "geography/atlas.html", "geography/nacre.geojson", "geography/country-codes.json", "relationships/*.svg",
        *RELATIONSHIP_PAGES, "scripts/browser-footer.css", "scripts/browser-footer.js",
        "relationships/pivotick.js", "relationships/pivotick-index.json", "relationships/world.json",
        "relationships/vendor/pivotick/*",
        "relationships/base.json", "relationships/attack.json", "relationships/report-discrepancies.json",
    ]
    resources = sorted(path.relative_to(ROOT).as_posix() for pattern in patterns
                       for path in ROOT.glob(pattern) if path.is_file())
    for path in resources:
        (work / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, work / path)
    # The source checkout has no rendered chapters. Use the local book in built copies.
    footer = work / "scripts/browser-footer.js"
    script = footer.read_text(encoding="utf-8").replace(PAGES, "../")
    script = script.replace("const generated = null;", f"const generated = {json.dumps(generated)};")
    footer.write_text(script, encoding="utf-8")
    # Replace the GitHub navigation paragraph with MISP Book's home layout.
    heading, navigation, body = readme.split("\n\n", 2)
    if f"]({PAGES})" not in navigation:
        raise ValueError("Expected the README navigation paragraph after the title")
    intro = (ROOT / "scripts/book-intro.qmd").read_text(encoding="utf-8")
    chapters = prepare_chapters(work, f"{heading}\n\n{intro}\n{body}", revision, resources=resources)
    shutil.copyfile(ROOT / "scripts/book.css", work / "book.css")
    shutil.copyfile(pdf, work / PDF_NAME)
    config = {
        "project": {"type": "book", "output-dir": "_site", "resources": [*resources, PDF_NAME]},
        "book": {
            "title": title, "subtitle": subtitle, "chapters": chapters,
            "author": "The MISP Project & Contributors", "date": generated,
            "site-url": PAGES, "favicon": MISP_LOGO, "search": True,
            "repo-url": REPOSITORY, "repo-branch": "main", "repo-actions": ["issue"],
            "sidebar": {
                "logo": MISP_LOGO, "style": "docked", "collapse-level": 1,
                "tools": [{"icon": "file-pdf", "text": "Download PDF", "href": PDF_NAME}],
            },
            "page-footer": {
                "left": f"[{title} on GitHub]({REPOSITORY}) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)",
                "center": [
                    {"text": "Book home", "href": "index.qmd"},
                    {"text": "Atlas", "href": "geography/atlas.html"},
                    {"text": "Explorer", "href": "relationships/explorer.html"},
                    {"text": "Pivotick", "href": "relationships/pivotick.html"},
                    {"text": "Download PDF", "href": PDF_NAME},
                ],
                "right": f"Generated {generated} · Built with [Quarto](https://quarto.org)",
            },
        },
        "execute": {"enabled": False},
        "format": {"html": {
            "grid": {"sidebar-width": "260px", "body-width": "850px", "margin-width": "220px"},
            "theme": {
                "light": ["cosmo", "assets/misp.scss"],
                "dark": ["darkly", "assets/misp.scss"],
            },
            "toc": True, "toc-depth": 3, "number-sections": False,
            "code-copy": True, "code-overflow": "wrap", "code-block-bg": True,
            "link-external-newwindow": True, "css": "book.css",
        }},
    }
    (work / "_quarto.yml").write_text(json.dumps(config, indent=2), encoding="utf-8")
    subprocess.run(["quarto", "render", "--to", "html"], cwd=work, check=True)
    shutil.copytree(work / "_site", ROOT / "_site", dirs_exist_ok=True)
    print(f"Site written to {ROOT / '_site'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "_book" / PDF_NAME,
                        help="PDF path (default: _book/synthetic-exercise-world.pdf)")
    parser.add_argument("--revision", default="main",
                        help="GitHub source revision used for links to repository files")
    parser.add_argument("--site", action="store_true", help="Also build the Quarto HTML book in _site/")
    args = parser.parse_args()
    if not shutil.which("quarto"):
        parser.error("Quarto 1.9.38 must be installed and on PATH")

    # Both formats belong to one build, even if rendering crosses midnight.
    generated = datetime.now(timezone.utc).date().isoformat()
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    title, _, subtitle = readme.splitlines()[0].removeprefix("# ").partition(" - ")

    with tempfile.TemporaryDirectory(prefix="sewf-quarto-") as temp:
        work = Path(temp)
        chapters = prepare_chapters(work, readme, args.revision)
        stage_template(work, generated)
        shutil.copyfile(ROOT / "scripts" / "pdf-table-layout.lua", work / "pdf-table-layout.lua")
        config = {
            "project": {"type": "book", "output-dir": "_book"},
            "book": {
                "title": title, "subtitle": subtitle, "author": "The MISP Project & Contributors",
                "date": generated, "output-file": Path(PDF_NAME).stem, "chapters": chapters,
            },
            "execute": {"enabled": False},
            "format": {"typst": {
                "papersize": "a4", "toc": True, "toc-depth": 1, "number-sections": False,
                "fontsize": "10.5pt", "mainfont": "Source Sans 3", "codefont": "Source Code Pro",
                "font-paths": ["assets/pdf/fonts"],
                "template-partials": ["assets/pdf/typst-show.typ"],
                "filters": [
                    {"path": "assets/pdf/pdf-layout.lua", "at": "post-quarto"},
                    {"path": "pdf-table-layout.lua", "at": "post-quarto"},
                ],
            }},
        }
        # JSON is also valid YAML.
        (work / "_quarto.yml").write_text(json.dumps(config, indent=2), encoding="utf-8")
        subprocess.run(["quarto", "render", "--to", "typst"], cwd=work, check=True)
        pdf = work / "_book" / PDF_NAME
        args.output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(pdf, args.output)
        print(f"PDF written to {args.output.resolve()}")
        if args.site:
            with tempfile.TemporaryDirectory(prefix="sewf-html-") as site_temp:
                site = Path(site_temp)
                stage_assets(site, ["assets/misp.scss"])
                shutil.copyfile(work / MISP_LOGO, site / MISP_LOGO)
                build_site(site, readme, args.revision, title, subtitle, args.output, generated)


if __name__ == "__main__":
    main()
