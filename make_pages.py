"""Write the CV lists of the website from the entries in data/.

Run it before building the site: python make_pages.py
The lists go to CV/generated/, and the pages include them.
"""
import re
from itertools import groupby
from pathlib import Path

import yaml

ROOT = Path(__file__).parent
OUT = ROOT / "CV" / "generated"
ME = "Mary B."
LEADING = ("PI", "Co-PI")


def load(section):
    text = (ROOT / "data" / f"{section}.yaml").read_text(encoding="utf-8")
    return yaml.safe_load(text) or []


def md(text):
    """Escape the characters that Markdown would interpret."""
    return re.sub(r"([\\`*_\[\]{}<>$|])", r"\\\1", str(text))


def link(label, url):
    return f"[{label}](<{url}>)"


def sentence(text):
    text = md(text)
    return text if text.endswith((".", "!", "?")) else text + "."


def year(value):
    return int(str(value)[:4]) if value else None


def last_year(ref):
    if ref.get("start"):
        return year(ref.get("end")) or 9999
    return year(ref.get("year")) or 0


def period(ref):
    if not ref.get("start"):
        return str(ref.get("year", ""))
    start, end = year(ref["start"]), year(ref.get("end"))
    if end is None:
        return f"{start} – now"
    return str(start) if start == end else f"{start} – {end}"


def newest_first(refs):
    return sorted(refs, key=lambda r: (last_year(r), year(r.get("start")) or 0), reverse=True)


def authors2md(names):
    return ", ".join(f"**{md(n)}**" if n == ME else md(n) for n in names)


def publication2md(ref):
    where = f"*{md(ref['journal'])}*"
    if ref.get("volume"):
        where += f" {md(ref['volume'])}"
        where += f"({md(ref['issue'])})" if ref.get("issue") else ""
    if ref.get("pages"):
        where += f", {md(ref['pages'])}"
    if ref["kind"] == "preprint":
        where += " (preprint)"
    txt = f"- {authors2md(ref['authors'])} ({ref['year']}). {sentence(ref['title'])} {where}."
    if ref.get("doi"):
        txt += " " + link(f"doi:{md(ref['doi'])}", f"https://doi.org/{ref['doi']}")
    return txt + links2md(ref, {"data_url": "📊 Data", "code_url": "🧮 Code"})


def talk2md(ref):
    if ref.get("authors"):
        who = authors2md(ref["authors"])
    elif ref.get("lead"):
        who = f"{md(ref['lead'])} et al."
    else:
        who = f"**{ME}**"
    return (f"- {who} ({ref['year']}). {sentence(ref['title'])} *{md(ref['event'])}*."
            + links2md(ref, {"url": "🔗 Link", "slides_url": "🖼️ Slides",
                             "recording_url": "🎥 Recording"}))


def links2md(ref, labels):
    return "".join(f" · {link(label, ref[field])}"
                   for field, label in labels.items() if ref.get(field))


def simple2md(ref):
    """Awards, degrees, positions, teaching and community service."""
    title = f"**{md(ref['title'])}**"
    title += f", {md(ref['place'])}" if ref.get("place") else ""
    when = f" _({period(ref)})_" if period(ref) else ""
    details = f"\n  - {sentence(ref['summary'])}" if ref.get("summary") else ""
    return f"- {title}{when}{links2md(ref, {'url': '🔗 Link'})}{details}"


def software2md(ref):
    name = link(f"**{md(ref['name'])}**", ref["url"]) if ref.get("url") else f"**{md(ref['name'])}**"
    return f"- {name} ({md(ref['role']).lower()}): {sentence(ref['title'])}"


def projects2md(refs):
    rows = ["| Project | Years | Role | Topic | Funder |", "|---|---|---|---|---|"]
    for ref in newest_first(refs):
        name = md(ref["name"])
        name = link(name, ref["url"]) if ref.get("url") else name
        rows.append(f"| {name} | {period(ref)} | {md(ref['role'])} | {md(ref['title'])} "
                    f"| {md(ref.get('funder', ''))} |")
    return "\n".join(rows)


def by_year(refs, ref2md):
    parts = []
    refs = sorted(refs, key=lambda r: r["year"], reverse=True)
    for key, group in groupby(refs, key=lambda r: r["year"]):
        parts += [f"### 🗓️ {key}", "\n\n".join(ref2md(ref) for ref in group)]
    return "\n\n".join(parts)


def bullets(refs, ref2md=simple2md):
    return "\n".join(ref2md(ref) for ref in newest_first(refs))


def kind(refs, *kinds):
    return [ref for ref in refs if ref["kind"] in kinds]


def pages():
    """Every list of the website, by file name."""
    publications, talks = load("publications"), load("talks")
    teaching, community = load("teaching"), load("community")
    projects, positions = load("projects"), load("positions")
    current = [ref for ref in positions if ref.get("start") and not ref.get("end")]
    leading = [ref for ref in projects if ref["role"].startswith(LEADING)]
    others = [ref for ref in projects if ref not in leading]
    return {
        "articles": by_year(kind(publications, "article", "preprint"), publication2md),
        "conference_papers": bullets(kind(publications, "conference"), publication2md),
        "talks": by_year(kind(talks, "conference"), talk2md),
        "invited": bullets(kind(talks, "invited", "keynote"), talk2md),
        "awards": bullets(load("awards")),
        "education": bullets(load("education")),
        "past_positions": bullets([ref for ref in positions if ref not in current]),
        "current_position": bullets(current),
        "lectures": bullets(kind(teaching, "lecture")),
        "supervision": bullets(kind(teaching, "supervision")),
        "organisation": bullets(kind(community, "organisation")),
        "editorial": bullets(kind(community, "editorial")),
        "review": bullets(kind(community, "review")),
        "network": bullets(kind(community, "network")),
        "outreach": bullets(kind(community, "outreach")),
        "software": "\n".join(software2md(ref) for ref in load("software")),
        "projects_leading": projects2md(leading),
        "projects_others": projects2md(others),
    }


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, text in pages().items():
        (OUT / f"{name}.md").write_text(text + "\n", encoding="utf-8")
    print(f"Lists written to {OUT.relative_to(ROOT)}/")
