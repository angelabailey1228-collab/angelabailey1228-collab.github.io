"""Manage a local portfolio with the Python 3.10+ standard library. No uploads."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote
from tools.build_site import build_site

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "projects"
FEATURED = ROOT / "featured.json"
GROUPS = {
    "analysis": "Data analysis",
    "model": "Model evaluation",
    "quant": "Quantitative tools",
}
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def as_json(file, obj):
    temp = file.with_suffix(file.suffix + ".tmp")
    temp.write_bytes((json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode())
    temp.replace(file)


def read(file):
    return json.loads(file.read_text(encoding="utf-8-sig"))


def plain(s):
    if not isinstance(s, str) or not s.strip() or any(c in s for c in "\n\r|<>[]"):
        raise ValueError("Use one line without pipes or angle or square brackets.")
    return s.strip()


def valid_id(s):
    if not SLUG.fullmatch(s) or re.fullmatch(r"con|nul|prn|aux|com\d|lpt\d", s):
        raise ValueError("Use lowercase words or digits separated by hyphens, e.g. credit-risk.")
    return s


def collect():
    records = {}
    for meta in sorted(BASE.glob("*/project.json")):
        slug = valid_id(meta.parent.name)
        if slug == TEAM["slug"]:
            raise ValueError("Duplicate external repository identifier")
        folder = meta.parent
        if folder.resolve().parent != BASE or not (folder / "README.md").is_file():
            raise ValueError(f"{slug} has an invalid folder or missing README.md")
        item = read(meta)
        for k in ["title", "context", "method", "summary"]:
            item[k] = plain(item[k])
        if item["group"] not in GROUPS or not isinstance(item.get("order", 500), int):
            raise ValueError(f"{slug} has an invalid group or order")
        demo = item.get("demo")
        if demo and (not re.fullmatch(r"[a-zA-Z0-9_-]+\.py", demo)
                     or not (folder / demo).is_file() or (folder / demo).resolve().parent != folder):
            raise ValueError(f"{slug} has an invalid script path")
        records[slug] = item
    return dict(sorted(records.items(), key=lambda pair: pair[1].get("order", 500)))


SITE = "https://angelabailey1228-collab.github.io/"
TEAM = {"slug": "lamp-ft", "title": "LAMP-FT", "url": "https://github.com/Wjs0620/think-speak-decision-"}


def render(items, pins):
    if len(pins) != 4 or len(set(pins)) != 4:
        raise ValueError("Select four distinct figures.")
    images = []
    for slug in pins:
        if slug not in items or not (BASE / slug / "cover.png").is_file():
            raise ValueError(f"Missing project or cover.png for {slug}")
        p = items[slug]
        images.append(f"[![{p['title']} · {p['summary']}](projects/{slug}/cover.png)](projects/{slug}/README.md)")
    sections = [
        "# Angela Bailey",
        "Statistics · East China Normal University",
        f"[Website]({SITE}) · [Profile](profile/README.md) · [Research notes (PDF)](Angela_Bailey.pdf) · "
        f"[QuantLens demo]({SITE}projects/quantlens/QuantLens_Demo.html)",
        "## Run a check",
        "How much does stratification help with a budget of 500 labels? "
        "Recompute the reduction in accuracy RMSE from the [simulation results](projects/sampling-audit/results.csv). "
        "All scripts use the Python 3.10+ standard library.",
        "```bash\npython portfolio.py run sampling-audit\npython -m unittest -q\n```",
        "## Project index",
    ]
    for group, label in GROUPS.items():
        rows = ["| Project | Finding | Files |", "| --- | --- | --- |"]
        for slug, p in items.items():
            if p["group"] != group:
                continue
            path = "projects/" + slug
            links = []
            if p.get("demo"):
                links.append(f"[Python]({path}/{p['demo']})")
            if (BASE / slug / "results.csv").is_file():
                links.append(f"[CSV]({path}/results.csv)")
            if slug == "quantlens":
                links += [f"[Demo]({SITE}{path}/QuantLens_Demo.html)", f"[PRD]({path}/QuantLens_Demo_PRD.docx)"]
            rows.append(f"| **[{p['title']}]({path}/README.md)**<br>{p['method']} | {p['summary']} | {' · '.join(links)} |")
        if len(rows) > 2:
            sections += ["### " + label, "\n".join(rows)]
    sections += [
        f"**Team repository** · [{TEAM['title']}]({TEAM['url']})",
        "## Selected results",
        "| " + " | ".join(images[:2]) + " |\n| :---: | :---: |\n| " + " | ".join(images[2:]) + " |",
        "## Reproducibility",
        "Scripts with CSV files recompute selected metrics from published aggregates. "
        "The other examples use synthetic inputs to illustrate a method. "
        "Each project documents its scope, data sources and limitations.",
        "```bash\npython portfolio.py run     # Run all registered scripts\n"
        "python portfolio.py check   # Check local links and generated files\n```",
        "[Build the site and add a project](MAINTAIN.md)",
    ]
    return "\n\n".join(sections) + "\n"


def validate(markdown):
    count = 0
    for page in [ROOT / "README.md", ROOT / "MAINTAIN.md", ROOT / "profile/README.md",
                 *sorted(BASE.glob("*/README.md"))]:
        body = markdown if page == ROOT / "README.md" else page.read_text(encoding="utf-8-sig")
        for link in re.findall(r"\]\(([^)]+)\)", body):
            if link.startswith(("https://", "#")):
                continue
            target = (page.parent / unquote(link.split("#")[0])).resolve()
            if not target.is_relative_to(ROOT) or (target != ROOT / "README.md" and not target.is_file()) or ".git" in target.parts:
                raise ValueError(f"{page.name} has a broken link to {link}")
            count += 1
    return count


def build(check=False, new_pins=None):
    items = collect()
    pins = new_pins if new_pins is not None else read(FEATURED)
    page = render(items, pins)
    count = validate(page)
    build_site(ROOT, items, pins, check, team=TEAM)
    home = ROOT / "README.md"
    if check:
        if home.read_text(encoding="utf-8-sig") != page:
            raise ValueError("Stale README. Run python portfolio.py build.")
    else:
        if new_pins is not None:
            as_json(FEATURED, new_pins)
        updated = home.with_suffix(".md.tmp")
        updated.write_bytes(page.encode("utf-8"))
        updated.replace(home)
    print(f"{len(items)} local projects, {count} valid local links. Site and README in sync.")


def new_project():
    print("Create a local project and rebuild both indexes. Press Ctrl+C to cancel.")
    slug = valid_id(input("Folder name, e.g. credit-risk > ").strip())
    if slug == TEAM["slug"]:
        raise ValueError("This identifier belongs to an external repository.")
    dest = BASE / slug
    if dest.exists():
        raise ValueError("This folder already exists.")
    group_id = input("Group  1 Data analysis  2 Model evaluation  3 Quantitative tools > ").strip()
    if group_id not in ("1", "2", "3"):
        raise ValueError("Choose 1, 2 or 3.")
    p = dict(group=list(GROUPS)[int(group_id)-1], order=10+max([r.get("order", 500) for r in collect().values()] or [0]))
    for field, label in [("title", "Title"), ("context", "Role or scope"), ("method", "Methods"), ("summary", "One finding or question")]:
        p[field] = plain(input(label + " > "))
    draft = (f"# {p['title']}\n\n**{p['context']}** · {p['method']}\n\n{p['summary']}\n\n"
             "<!-- Document the question, role, evidence, reproducible steps and limitations. Link only public material. -->\n\n"
             "[Back to projects](../../README.md)\n")
    dest.mkdir()
    (dest / "README.md").write_bytes(draft.encode("utf-8"))
    as_json(dest / "project.json", p)
    build()
    print(f"Created projects/{slug}. Complete its README.md before publishing.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for cmd in ("build", "check", "new"):
        commands.add_parser(cmd)
    run = commands.add_parser("run", help="Run all examples or a single project")
    run.add_argument("slug", nargs="?", type=valid_id)
    feature = commands.add_parser("feature")
    feature.add_argument("slug", type=valid_id)
    feature.add_argument("slot", type=int, choices=range(1, 5))
    args = parser.parse_args()
    if args.action == "new":
        new_project()
    elif args.action == "feature":
        pins = read(FEATURED)
        pos = args.slot - 1
        if args.slug in pins:
            pins[pins.index(args.slug)] = pins[pos]
        pins[pos] = args.slug
        build(new_pins=pins)
    elif args.action == "run":
        items = collect()
        if args.slug:
            if not items.get(args.slug, {}).get("demo"):
                raise ValueError(f"No runnable example for {args.slug}")
            items = {args.slug: items[args.slug]}
        for slug, p in items.items():
            if p.get("demo"):
                print(f"\n--- {p['title']} ---", flush=True)
                subprocess.run([sys.executable, "-B", "-X", "utf8", p["demo"]], cwd=BASE / slug, check=True)
    else:
        build(check=args.action == "check")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"Error: {error}")
