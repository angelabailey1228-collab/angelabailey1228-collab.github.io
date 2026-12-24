"""Build an offline-friendly GitHub Pages index with Python's standard library."""
from html import escape
import csv
import json
from pathlib import Path
import re
from urllib.parse import quote, unquote, urlsplit


TOKEN = "__PORTFOLIO_DATA__"
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
INLINE = re.compile(
    r"(?P<code>\x60[^\x60]+\x60)|(?P<strong>\*\*.+?\*\*)|"
    r"(?P<image>!)?\[(?P<label>[^]]+)\]\((?P<url>[^()]+)\)"
)
HEADING = re.compile(r"^(#{1,6})\s+(.+)")
BULLET = re.compile(r"^([-*+]|\d+\.)\s+(.+)")


def _link(root, folder, href, image):
    """Resolve links relative to their source README. Allow only HTTPS and local files."""
    href = href.strip()
    if not href or "\\" in href or any(ord(c) < 32 for c in href):
        raise ValueError("Invalid Markdown link")
    url = urlsplit(href)
    if url.scheme or url.netloc:
        if not (url.scheme == "https" and url.hostname and not image and not url.username):
            raise ValueError(f"Only HTTPS links and local images are supported. Check {href}")
        return href, ' target="_blank" rel="noopener noreferrer"'
    if href.startswith("#"):
        return href, ""

    dest = (folder / unquote(url.path)).resolve()
    if not dest.is_relative_to(root):
        raise ValueError(f"Path leaves the repository in {href}")
    rel = dest.relative_to(root)
    if any(part.startswith(".") for part in rel.parts):
        raise ValueError(f"Hidden path in {href}")
    path = rel.as_posix()
    if not image:
        if path == "README.md":
            return "#home", ""
        if path == "profile/README.md":
            return "#profile", ""
        if re.fullmatch(r"projects/[a-z0-9-]+/README\.md", path):
            return "#project/" + rel.parts[1], ""
    if not dest.is_file():
        raise ValueError(f"Missing file {path}")
    if image and dest.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"):
        raise ValueError(f"Invalid image format for {path}")
    extra = ' target="_blank" rel="noopener noreferrer"' if dest.suffix.lower() in (".pdf", ".html") else ""
    return quote(path) + ("#" + quote(url.fragment) if url.fragment else ""), extra


def _inline(root, folder, text):
    fragments, pos = [], 0
    for token in INLINE.finditer(text):
        fragments.append(escape(text[pos:token.start()]))
        if token["code"]:
            fragments.append("<code>" + escape(token[0][1:-1]) + "</code>")
        elif token["strong"]:
            fragments.append("<strong>" + _inline(root, folder, token[0][2:-2]) + "</strong>")
        else:
            url, attrs = _link(root, folder, token["url"], token["image"])
            url, label = escape(url), escape(token["label"])
            if token["image"]:
                fragments.append(f'<img src="{url}" alt="{label}" loading="lazy">')
            else:
                fragments.append(f'<a href="{url}"{attrs}>{label}</a>')
        pos = token.end()
    fragments.append(escape(text[pos:]))
    return "".join(fragments)


def _table(lines, inline):
    rows = [[cell.strip() for cell in line[1:-1].split("|")] for line in lines]
    if len(rows) < 2 or not all(re.fullmatch(r":?-+:?", cell) for cell in rows[1]):
        raise ValueError(f"Missing table separator for {lines[0]}")
    if any(len(r) != len(rows[1]) for r in rows):
        raise ValueError(f"Inconsistent cell count in {lines[0]}")

    def row(cells, tag):
        result = []
        for sep, cell in zip(rows[1], cells):
            align = "center" if sep.startswith(":") and sep.endswith(":") else (
                "right" if sep.endswith(":") else "left"
            )
            scope = ' scope="col"' if tag == "th" else ""
            result.append(f'<{tag}{scope} align="{align}">{inline(cell)}</{tag}>')
        return "<tr>" + "".join(result) + "</tr>"

    return ('<div class="table-wrap"><table><thead>' + row(rows[0], "th") +
            "</thead><tbody>" + "".join(row(r, "td") for r in rows[2:]) +
            "</tbody></table></div>")


def _render(root, page):
    """Render the limited, escaped Markdown used by project and profile pages."""
    if not page.resolve().is_relative_to(root) or not page.is_file():
        raise ValueError(f"Cannot read {page.name}")
    raw = page.read_text(encoding="utf-8-sig")
    lines = re.sub(r"<!--.*?-->", "", raw, flags=re.S).splitlines()
    blocks, i = [], 0

    def inline(text):
        return _inline(root, page.parent, text)

    while i < len(lines):
        line = lines[i].strip()
        i += 1
        if not line:
            continue
        if line.startswith("\x60\x60\x60"):
            begin = i
            while i < len(lines) and lines[i].strip() != "\x60\x60\x60":
                i += 1
            if i == len(lines):
                raise ValueError(f"Unclosed code fence in {page}")
            blocks.append("<pre><code>" + escape("\n".join(lines[begin:i])) + "</code></pre>")
            i += 1
        elif heading := HEADING.match(line):
            tag = "h" + str(len(heading[1]))
            blocks.append(f"<{tag}>{inline(heading[2])}</{tag}>")
        elif bullet := BULLET.match(line):
            ordered = bullet[1].endswith(".")
            tag = "ol" if ordered else "ul"
            body = [bullet[2]]
            while i < len(lines) and (item := BULLET.match(lines[i].strip())):
                if item[1].endswith(".") != ordered:
                    break
                body.append(item[2])
                i += 1
            blocks.append(f"<{tag}>" + "".join(f"<li>{inline(s)}</li>" for s in body) + f"</{tag}>")
        elif line.startswith("|") and line.endswith("|"):
            rows = [line]
            while i < len(lines) and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                rows.append(lines[i].strip())
                i += 1
            blocks.append(_table(rows, inline))
        elif line.startswith("![") and INLINE.fullmatch(line):
            blocks.append("<figure>" + inline(line) + "</figure>")
        else:
            blocks.append("<p>" + inline(line) + "</p>")
    return "\n".join(blocks)


def build_site(root: Path, items: dict, pins: list, check=False, *, team=None):
    """Refresh index.html or verify the existing file without writing in check mode."""
    root = Path(root).resolve()
    template = (root / "tools/template.html").read_text(encoding="utf-8-sig")
    if template.count(TOKEN) != 1:
        raise ValueError("Expected exactly one " + TOKEN)
    entries = []
    for slug, item in items.items():
        if not SLUG.fullmatch(slug):
            raise ValueError("Invalid project ID")
        folder = root / "projects" / slug
        cover = folder / "cover.png"
        entries.append({
            **item,
            "slug": slug,
            "csv": (folder / "results.csv").is_file(),
            "html": _render(root, folder / "README.md"),
            "cover": cover.relative_to(root).as_posix() if cover.is_file() else None,
        })
    if len(pins) != 4 or len(set(pins)) != 4 or not set(pins).issubset(
            entry["slug"] for entry in entries if entry["cover"]):
        raise ValueError("Select four different projects with a cover image.")
    data = {"items": entries, "pins": pins, "profile": _render(root, root / "profile/README.md")}
    data["team"] = team
    audit = root / "projects/sampling-audit/results.csv"
    if audit.is_file():
        with audit.open(encoding="utf-8-sig", newline="") as f:
            scores = {(row["design"], int(row["n"])): float(row["rmse"]) * 100 for row in csv.DictReader(f)}
        data["audit"] = [[n, scores["B1", n], scores["RF8_neyman", n]] for n in (100, 250, 500, 1000)]
    # Do not allow an embedded string to close the data script element.
    payload = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    payload = payload.replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
    result = template.replace(TOKEN, payload)
    target = root / "index.html"
    if check:
        if not target.is_file() or target.read_text(encoding="utf-8-sig") != result:
            raise ValueError("Stale HTML. Run python portfolio.py build.")
    else:
        temp = target.with_suffix(".html.tmp")
        temp.write_bytes(result.encode("utf-8"))
        temp.replace(target)
