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
    "analysis": "商业与数据分析",
    "model": "机器学习与统计推断",
    "quant": "量化研究与产品",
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
        raise ValueError("字段请使用单行纯文本，不含竖线、尖括号或方括号。")
    return s.strip()


def valid_id(s):
    if not SLUG.fullmatch(s) or re.fullmatch(r"con|nul|prn|aux|com\d|lpt\d", s):
        raise ValueError("项目代号请使用小写字母、数字和单个连接符，例如 credit-risk。")
    return s


def collect():
    records = {}
    for meta in sorted(BASE.glob("*/project.json")):
        slug = valid_id(meta.parent.name)
        folder = meta.parent
        if folder.resolve().parent != BASE or not (folder / "README.md").is_file():
            raise ValueError(f"{slug} 目录异常或缺少 README.md")
        item = read(meta)
        for k in ["title", "context", "method", "summary"]:
            item[k] = plain(item[k])
        if item["group"] not in GROUPS or not isinstance(item.get("order", 500), int):
            raise ValueError(f"{slug} 分类或顺序无效")
        demo = item.get("demo")
        if demo and (not re.fullmatch(r"[a-zA-Z0-9_-]+\.py", demo)
                     or not (folder / demo).is_file() or (folder / demo).resolve().parent != folder):
            raise ValueError(f"{slug} 示例路径不合法")
        records[slug] = item
    return dict(sorted(records.items(), key=lambda pair: pair[1].get("order", 500)))


def render(items, pins):
    if len(pins) != 4 or len(set(pins)) != 4:
        raise ValueError("首页需要四个不同的精选项目。")
    images = []
    for slug in pins:
        if slug not in items or not (BASE / slug / "cover.png").is_file():
            raise ValueError(f"请先为 {slug} 准备项目说明和 cover.png。")
        p = items[slug]
        images.append(f"[![{p['title']} · {p['summary']}](projects/{slug}/cover.png)](projects/{slug}/README.md)")
    sections = [
        "![王贝乐 · 华东师范大学统计学 · 数据分析、量化研究与 AI 产品](assets/masthead.png)",
        "**[在线作品集](https://angelabailey1228-collab.github.io/)　 /　 [作品集 PDF](Beile_Portfolio.pdf)　 /　 [经历与荣誉](profile/README.md)　 /　 [体验 QuantLens](https://angelabailey1228-collab.github.io/projects/quantlens/QuantLens_Demo.html)　 /　 [产品需求文档](projects/quantlens/QuantLens_Demo_PRD.docx)**",
        "我在华东师范大学读统计学。我关心怎样用有限的标注预算评估模型，以及怎样把复杂的量化结果讲给业务团队听。",
        "## 成果速览",
        "| " + " | ".join(images[:2]) + " |\n| :---: | :---: |\n| " + " | ".join(images[2:]) + " |",
        "点击图表可查看实验设计、数据口径与复核代码。",
        f"## 项目索引 · {len(items)} 项",
    ]
    for group, label in GROUPS.items():
        rows = ["| 项目 | 方法 | 关键问题或发现 |", "| --- | --- | --- |"]
        for slug, p in items.items():
            if p["group"] == group:
                rows.append(f"| **[{p['title']}](projects/{slug}/README.md)**<br>{p['context']} | {p['method']} | {p['summary']} |")
        if len(rows) > 2:
            sections += ["### " + label, "\n".join(rows)]
    demos = sum(bool(p.get("demo")) for p in items.values())
    sections += [
        "## 数据与复核",
        "课程项目提供团队实验的汇总值与复核脚本。研究、竞赛和量化产品中的独立示例使用模拟数据，原始问卷、患者记录、交易策略和合作方内部资料不在仓库中。",
        f"在仓库根目录运行下列命令可依次查看 {demos} 个已登记示例。当前版本使用 Python 3.10 或更高版本的标准库。",
        "```bash\npython portfolio.py run\n```",
        "[查看维护说明](MAINTAIN.md)",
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
                raise ValueError(f"{page.name} 无效链接 {link}")
            count += 1
    return count


def build(check=False, new_pins=None):
    items = collect()
    page = render(items, new_pins if new_pins is not None else read(FEATURED))
    count = validate(page)
    build_site(ROOT, items, new_pins if new_pins is not None else read(FEATURED), check)
    home = ROOT / "README.md"
    if check:
        if home.read_text(encoding="utf-8-sig") != page:
            raise ValueError("首页尚未更新，请运行 python portfolio.py build")
    else:
        if new_pins is not None:
            as_json(FEATURED, new_pins)
        updated = home.with_suffix(".md.tmp")
        updated.write_bytes(page.encode("utf-8"))
        updated.replace(home)
    print(f"{len(items)} 个项目，{count} 个本地链接有效，网站与仓库首页已同步。")


def new_project():
    print("在本地新建目录，同步更新网站和仓库首页。取消请按 Ctrl+C。")
    slug = valid_id(input("英文代号，如 credit-risk > ").strip())
    dest = BASE / slug
    if dest.exists():
        raise ValueError("该目录已存在，请使用不同代号。")
    group_id = input("方向  1 商业与数据分析  2 机器学习与统计推断  3 量化研究与产品 > ").strip()
    if group_id not in ("1", "2", "3"):
        raise ValueError("请填入 1、2 或 3。")
    p = dict(group=list(GROUPS)[int(group_id)-1], order=10+max([r.get("order", 500) for r in collect().values()] or [0]))
    for field, label in [("title", "项目名称"), ("context", "角色或课程"), ("method", "核心方法"), ("summary", "一句话发现或问题")]:
        p[field] = plain(input(label + " > "))
    draft = (f"# {p['title']}\n\n**{p['context']}** · {p['method']}\n\n{p['summary']}\n\n"
             "<!-- 请补充研究问题、个人分工、可复核结果与局限。只在此处链接获准公开的材料。 -->\n\n"
             "[返回作品集](../../README.md)\n")
    dest.mkdir()
    (dest / "README.md").write_bytes(draft.encode("utf-8"))
    as_json(dest / "project.json", p)
    build()
    print(f"已登记 projects/{slug}，请在项目 README.md 补充细节。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for cmd in ("build", "check", "new", "run"):
        commands.add_parser(cmd)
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
        for slug, p in collect().items():
            if p.get("demo"):
                print(f"\n--- {p['title']} ---", flush=True)
                subprocess.run([sys.executable, "-B", "-X", "utf8", p["demo"]], cwd=BASE / slug, check=True)
    else:
        build(check=args.action == "check")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"未完成。{error}")
