#!/usr/bin/env python3
"""
Generate cv/cv.bib and cv/cv.tex from data/*.yaml.
Run from repository root.
"""
import os
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("PyYAML required: pip install pyyaml", file=sys.stderr)
    sys.exit(1)

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
CV_DIR = REPO_ROOT / "latex"
SKELETON_PATH = CV_DIR / "cv_skeleton.tex"
OUT_TEX_PATH = CV_DIR / "cv.tex"
OUT_BIB_PATH = CV_DIR / "cv.bib"


def load_yaml(name):
    path = DATA_DIR / f"{name}.yaml"
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def latex_escape(s):
    """Minimal LaTeX escaping. Does not escape braces so accent macros like {\\'e} stay valid."""
    if not s:
        return s
    s = s.replace("&", "\\&")
    s = s.replace("%", "\\%")
    s = s.replace("#", "\\#")
    s = s.replace("_", "\\_")
    s = s.replace("$", "\\$")
    s = s.replace("~", "\\textasciitilde{}")
    s = s.replace("^", "\\textasciicircum{}")
    # Common accents (produce {\'e} etc.; do not escape { } so these remain valid)
    s = s.replace("é", "{\\'e}")
    s = s.replace("è", "{\\`e}")
    s = s.replace("ê", "{\\^e}")
    s = s.replace("à", "{\\`a}")
    s = s.replace("ô", "{\\^o}")
    s = s.replace("ç", "{\\c c}")
    s = s.replace("ï", "{\\\"i}")
    s = s.replace("ë", "{\\\"e}")
    s = s.replace("ù", "{\\`u}")
    s = s.replace("î", "{\\^i}")
    s = s.replace("É", "{\\'E}")
    s = s.replace("È", "{\\`E}")
    return s


def bib_author(authors_str, bold_me=True):
    """Convert 'Pierre Jacquet, Camille Coti, ...' to LaTeX with bold for Pierre Jacquet (any position)."""
    if not authors_str:
        return ""
    # Note: re.sub (not str.lstrip) so names starting with a/n/d (e.g. "Andrea") are kept intact.
    parts = [re.sub(r"^and\s+", "", p.strip()) for p in re.split(r",\s*|\s+and\s+", authors_str)]
    parts = [p for p in parts if p]
    out = []
    for part in parts:
        if bold_me and ("P. Jacquet" in part or ("Jacquet" in part and "Pierre" in part)):
            out.append("\\textbf{Jacquet}, \\textbf{Pierre}")
        else:
            out.append(part)
    return " and ".join(out)


def format_venue_red(venue, abbr):
    """Format venue with red acronym for bib."""
    if not abbr:
        return latex_escape(venue)
    return f"{latex_escape(venue)} ({{\\textcolor{{red}}{{\\textit{{{abbr}}}}}}})"


def get_first_link_url(links, label_contains=None):
    if not links:
        return None
    for link in links:
        if label_contains is None or (label_contains and label_contains.lower() in link.get("label", "").lower()):
            return link.get("url")
    return links[0].get("url") if links else None


def latex_escape_url(url):
    """Escape URL for use in LaTeX \\href{}{} or \\url{} (e.g. % and #)."""
    if not url:
        return url
    return url.replace("%", "\\%").replace("#", "\\#")


def normalize_role_group(item):
    """
    Resolve the grouping key for a service entry.
    Prefer explicit role_group, with a backward-compatible fallback to role_type.
    """
    role_group = item.get("role_group")
    if role_group is not None and str(role_group).strip():
        return str(role_group).strip().lower()
    role_type = item.get("role_type")
    if role_type is None:
        return ""
    return re.sub(r"_+", "_", str(role_type).strip().lower().replace("-", "_").replace(" ", "_")).strip("_")


_MONTH_LABELS = {
    1: "January",
    2: "February",
    3: "March",
    4: "April",
    5: "May",
    6: "June",
    7: "July",
    8: "August",
    9: "September",
    10: "October",
    11: "November",
    12: "December",
}


def _month_num_to_sort_num(month_num):
    """Map optional month_num field to 1–12; 0 = missing/unknown."""
    if month_num is None or month_num == "":
        return 0
    try:
        mn = int(month_num)
    except (TypeError, ValueError):
        return 0
    return mn if 1 <= mn <= 12 else 0


def _month_num_to_label(month_num):
    """Map month_num to display month label."""
    mn = _month_num_to_sort_num(month_num)
    return _MONTH_LABELS.get(mn, "")


def _is_true(value):
    """Interpret booleans from YAML and common string/int forms."""
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return value != 0
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "y", "on"}
    return False


def _sort_talks_list(talks):
    """Reverse chronological by year then month; ties keep YAML file order."""

    def sort_key(ie):
        i, t = ie
        y = t.get("year")
        try:
            yi = int(y)
        except (TypeError, ValueError):
            yi = 0
        mn = _month_num_to_sort_num(t.get("month_num"))
        return (-yi, -mn, i)

    return [t for _, t in sorted(enumerate(talks), key=sort_key)]


def generate_bib(pub=None, interviews=None):
    """Generate bib content. If pub/interviews are None, load from data/ (allows injecting data in tests)."""
    if pub is None:
        pub = load_yaml("publications")
    if interviews is None:
        interviews = load_yaml("interviews")
    bib_entries = []

    # Papers: journal -> @article, conference -> @inproceedings
    for p in pub.get("papers", []):
        key = p["bib_key"]
        entry_type = p.get("entry_type", "conference")
        bib_type = "article" if entry_type == "journal" else "inproceedings"
        author = bib_author(p.get("authors", ""))
        title = "{{" + latex_escape(p["title"]) + "}}"
        venue_fmt = format_venue_red(p["venue"], p.get("abbr", ""))
        year = p["year"]

        lines = [f"@{bib_type}{{{key},", f"  TITLE = {title},", f"  AUTHOR = {{{author}}},"]
        if bib_type == "article":
            lines.append(f"  JOURNAL = {{{venue_fmt}}},")
        else:
            lines.append(f"  BOOKTITLE = {{{venue_fmt}}},")
        publisher = latex_escape(p.get("publisher", "IEEE"))
        lines.append(f"  PUBLISHER = {{{publisher}}},")
        lines.append(f"  year={{{year}}},")
        if p.get("pages"):
            lines.append(f"  pages={{{p['pages']}}},")
        if p.get("doi"):
            lines.append(f"  DOI = {{{p['doi']}}},")
        url = get_first_link_url(p.get("links"))
        if url:
            lines.append(f"  URL = {{{latex_escape_url(url)}}},")
        lines.append("}")
        bib_entries.append("\n".join(lines))

    # Press
    for p in pub.get("press", []):
        key = p["bib_key"]
        author = bib_author(p.get("authors", ""))
        title = "{{" + latex_escape(p["title"]) + "}}"
        journal = p.get("journal") or p.get("venue", "")
        year = p["year"]
        note_parts = []
        if p.get("note") and not p.get("note", "").startswith("http"):
            note_parts.append(latex_escape(p["note"]))
        url = get_first_link_url(p.get("links"))
        if not url and p.get("note", "").startswith("http"):
            url = p["note"]
        if url:
            note_parts.append(f"\\newline\\url{{{latex_escape_url(url)}}}")
        note = " ".join(note_parts) if note_parts else ""
        lines = [f"@article{{{key},", f"  TITLE = {title},", f"  AUTHOR = {{{author}}},", f"  JOURNAL = {{{latex_escape(journal)}}},", f"  YEAR = {{{year}}},"]
        if p.get("publisher"):
            lines.append(f"  PUBLISHER = {{{latex_escape(p['publisher'])}}},")
        if note:
            lines.append(f"  note = {{{note}}},")
        lines.append("}")
        bib_entries.append("\n".join(lines))

    # Theses
    for t in pub.get("theses", []):
        key = t["bib_key"]
        school = latex_escape(t.get("school", ""))
        title = "{{" + latex_escape(t["title"]) + "}}"
        year = t["year"]
        thesis_type = (t.get("thesis_type") or "phd").lower()
        if thesis_type == "masters":
            lines = [f"@mastersthesis{{{key},", f"  AUTHOR = {{Jacquet, Pierre}},", f"  title   = {title},", f"  school  = {{{school}}},", f"  year    = {{{year}}}", "}"]
        else:
            lines = [f"@phdthesis{{{key},", f"  AUTHOR = {{Jacquet, Pierre}},", f"  title   = {title},", f"  school  = {{{school}}},", f"  year    = {{{year}}}", "}"]
        bib_entries.append("\n".join(lines))

    # Interviews -> @misc
    for i in interviews.get("interviews", []):
        key = i["bib_key"]
        title = "{{" + latex_escape(i["title"]) + "}}"
        raw = i.get("authors", "")
        authors = latex_escape(raw.replace("Pierre Jacquet", "Jacquet, Pierre").replace("P. Jacquet", "Jacquet, Pierre"))
        year = i["year"]
        note = i.get("note", "")
        if note.startswith("http"):
            note = f"\\newline\\url{{{latex_escape_url(note)}}}"
        else:
            note = latex_escape(note)
        lines = [f"@misc{{{key},", f"  TITLE = {title},", f"  AUTHOR = {{{authors}}},", f"  YEAR = {{{year}}},", f"  note = {{{note}}}", "}"]
        bib_entries.append("\n".join(lines))

    return "\n\n".join(bib_entries)


def _link_label(label):
    """'[Short Paper]' -> 'Short Paper'."""
    return (label or "").strip().strip("[]").strip()


def generate_pub_links(p):
    """
    Build the clickable identifier line shown under a publication, e.g.
    'DOI: 10.1109/... · HAL: hal-0123 · Code'. Empty string when there is nothing to show.
    """
    parts = []
    doi = (p.get("doi") or "").strip()
    if doi:
        parts.append(f"\\href{{https://doi.org/{latex_escape_url(doi)}}}{{DOI: {latex_escape(doi)}}}")
    for link in p.get("links") or []:
        url = (link.get("url") or "").strip()
        if not url:
            continue
        label = _link_label(link.get("label"))
        if "hal.science" in url or "hal.archives-ouvertes.fr" in url:
            hal_id = url.rstrip("/").rsplit("/", 1)[-1]
            text = f"HAL: {latex_escape(hal_id)}"
        elif doi and "doi.org" in url:
            continue  # already shown as DOI
        else:
            text = latex_escape(label) or "Link"
        parts.append(f"\\href{{{latex_escape_url(url)}}}{{{text}}}")
    return " $\\cdot$ ".join(parts)


def _pub_label(bib_key):
    return f"pub:{bib_key}"


def format_authors(authors_str):
    """Escape an author list and underline Pierre Jacquet (as in the Awesome-CV publication style)."""
    out = latex_escape(authors_str or "")
    for name in ("Pierre Jacquet", "P. Jacquet"):
        out = out.replace(name, f"\\underline{{{name}}}")
    return out


def _format_pub_item(label, p, venue_line):
    lines = [f"\\cvpubitem{{{label}}}{{{_pub_label(p['bib_key'])}}}\\textit{{{latex_escape(p['title'])}}}"]
    lines.append(venue_line)
    if p.get("authors") and p.get("authors") != "Pierre Jacquet":
        lines.append(format_authors(p["authors"]))
    links = generate_pub_links(p)
    if links:
        lines.append(f"{{\\pubLinkStyle {links}}}")
    return "\\newline\n".join(lines)


def _paper_venue_line(p):
    venue = f"\\textbf{{{latex_escape(p.get('venue', ''))}}}"
    if p.get("abbr"):
        venue += f" (\\textcolor{{pubacronym}}{{\\textit{{{latex_escape(p['abbr'])}}}}})"
    parts = [venue]
    if p.get("publisher"):
        parts.append(latex_escape(p["publisher"]))
    if p.get("pages"):
        parts.append(f"pp.~{latex_escape(str(p['pages']))}")
    parts.append(str(p.get("year", "")))
    return ", ".join(x for x in parts if x)


# (heading, label prefix, selector)
_PUB_GROUPS = [
    ("International Peer-Reviewed Journals", "J",
     lambda p: p.get("section_cv") == "main" and p.get("entry_type") == "journal"),
    ("International Peer-Reviewed Conferences", "C",
     lambda p: p.get("section_cv") == "main" and p.get("entry_type", "conference") != "journal"),
    ("Workshops and Short Papers", "W", lambda p: p.get("section_cv") == "workshop"),
]


def compute_pub_labels(pub):
    """bib_key -> CV label (J1, C3, W2, T1), in the order generate_publications_section uses."""
    labels = {}
    for _, prefix, select in _PUB_GROUPS:
        for i, p in enumerate((p for p in pub.get("papers", []) if select(p)), 1):
            labels[p["bib_key"]] = f"{prefix}{i}"
    for i, t in enumerate(pub.get("theses", []), 1):
        labels[t["bib_key"]] = f"T{i}"
    return labels


_PUB_REF_RE = re.compile(r"\\ref\{pub:([^}]+)\}")


def resolve_pub_refs(tex, labels):
    """Replace every \\ref{pub:<bib_key>} by a clickable label, e.g. \\hyperlink{pub:scdisk}{C1}.
    Done here rather than by LaTeX \\label/\\ref, which needs several compiler passes (and printed
    "??" in the CI build). Unknown keys are reported on stderr and rendered as "??"."""
    def repl(m):
        key = m.group(1)
        if key not in labels:
            print(f"warning: \\ref{{pub:{key}}}: unknown bib_key in data/publications.yaml", file=sys.stderr)
            return "??"
        return f"\\hyperlink{{pub:{key}}}{{{labels[key]}}}"
    return _PUB_REF_RE.sub(repl, tex)


def generate_publications_section(pub):
    """All publication groups (journals J, conferences C, workshops W, theses T) in YAML order.
    Each item gets a hyperlink target pub:<bib_key>; the text cites it as \\ref{pub:<bib_key>},
    which resolve_pub_refs turns into its label (e.g. C3)."""
    out = []
    for heading, prefix, select in _PUB_GROUPS:
        papers = [p for p in pub.get("papers", []) if select(p)]
        if not papers:
            continue
        out.append(f"\\cvgroup{{{heading}}}")
        out.append("\\begin{cvpubs}")
        for i, p in enumerate(papers, 1):
            out.append(_format_pub_item(f"{prefix}{i}", p, _paper_venue_line(p)))
        out.append("\\end{cvpubs}")
    theses = pub.get("theses", [])
    if theses:
        out.append("\\cvgroup{Theses}")
        out.append("\\begin{cvpubs}")
        for i, t in enumerate(theses, 1):
            kind = "Master's thesis" if (t.get("thesis_type") or "phd").lower() == "masters" else "Ph.D. thesis"
            venue_line = f"\\textbf{{{kind}}}, {latex_escape(t.get('school', ''))}, {t.get('year', '')}"
            out.append(_format_pub_item(f"T{i}", t, venue_line))
        out.append("\\end{cvpubs}")
    return "\n".join(out)


_SUPERVISION_LEVELS = [
    ("phd", "PhD Students"),
    ("master", "Master Students"),
    ("intern", "Interns"),
    ("other", "Other Mentoring"),
]


def _supervision_level(entry):
    """Normalized level key; unknown or missing levels fall back to 'other' so no entry is dropped."""
    level = str(entry.get("level") or "").strip().lower()
    return level if level in {k for k, _ in _SUPERVISION_LEVELS} else "other"


def generate_supervision_section(supervision_data, known_keys=None):
    """Co-supervision & co-mentoring entries, grouped by level (see data/supervision.yaml).
    known_keys: bib_keys that have a label in the CV (papers and theses). When given, paper
    references not in it are skipped with a warning, instead of printing "??" in the PDF."""
    entries = (supervision_data or {}).get("students", []) or []
    out = []
    for level, heading in _SUPERVISION_LEVELS:
        group = [e for e in entries if _supervision_level(e) == level]
        if not group:
            continue
        out.append(f"\\cvgroup{{{heading}}}")
        out.append("\\begin{cvlist}")
        for e in group:
            head = f"\\textbf{{{latex_escape(e.get('name', ''))}}}"
            institution = (e.get("institution") or "").strip()
            if institution:
                head += f", {latex_escape(institution)}"
            meta = []
            papers = e.get("papers") or []
            if known_keys is not None:
                for k in papers:
                    if k not in known_keys:
                        print(f"warning: data/supervision.yaml: {e.get('name')}: unknown paper {k!r} "
                              f"(not a bib_key of data/publications.yaml), skipped", file=sys.stderr)
                papers = [k for k in papers if k in known_keys]
            if papers:
                refs = ", ".join(f"\\ref{{{_pub_label(k)}}}" for k in papers)
                meta.append(f"publication{'s' if len(papers) > 1 else ''} [{refs}]")
            period = (str(e.get("period") or "")).strip()
            if period:
                meta.append(latex_escape(period))
            share = (str(e.get("share") or "")).strip()
            if share:
                meta.append(f"{latex_escape(share)} supervision")
            if meta:
                head += " (" + ", ".join(meta) + ")"
            line = f"    \\item {head}"
            topic = (e.get("topic") or "").strip()
            if topic:
                line += f"\\newline\\textbf{{{latex_escape(topic)}}}"
            description = (e.get("description") or "").strip()
            if description:
                line += f"\\newline {latex_escape(description)}"
            out.append(line)
        out.append("\\end{cvlist}")
    return "\n".join(out)


# (heading, predicate on (domain, role_group)) -- an entry goes to the first matching group
_SERVICE_GROUPS = [
    ("Committees", lambda d, r: d == "conference"
     and r in {"pc_member", "pc_chair", "artifact_pc_member", "artifact_chair", "general_chair"}),
    ("Reviewing", lambda d, r: r in {"reviewer", "sub_reviewer", "editor"}),
    ("Organization", lambda d, r: d == "organization"),
]


def _service_years(item):
    years = item.get("years")
    if years:
        return sorted((int(y) for y in years), reverse=True)
    year = item.get("year")
    try:
        return [int(year)]
    except (TypeError, ValueError):
        return []


def _service_role(item, role_group):
    domain = item.get("domain")
    note = (item.get("note") or "").strip()
    prefix = (item.get("role_prefix") or "").strip()
    if prefix:
        return prefix, note
    if role_group == "sub_reviewer":
        return "Sub-reviewer", note
    if role_group == "reviewer" and domain in {"conference", "journal"}:
        return f"{domain.capitalize()} reviewer", note
    if domain == "organization" and note:
        # e.g. note "guide, session chair" is the role itself
        return note[0].upper() + note[1:], ""
    return (item.get("role_type") or "").strip(), note


def generate_service_section(service):
    """Service as three dated lists (Committees, Reviewing, Organization), most recent first.
    Each line: <year> | <Role>, <Venue (linked)> (<note>) [(also <other years>)]."""
    entries = service.get("entries", [])
    out = []
    used = set()
    for heading, select in _SERVICE_GROUPS:
        rows = []
        for idx, item in enumerate(entries):
            role_group = normalize_role_group(item)
            if idx in used or not select(item.get("domain"), role_group):
                continue
            used.add(idx)
            years = _service_years(item)
            role, note = _service_role(item, role_group)
            venue = latex_escape(item.get("venue", ""))
            url = (item.get("url") or "").strip()
            venue_tex = f"\\href{{{latex_escape_url(url)}}}{{{venue}}}" if url else venue
            line = f"{latex_escape(role)}, {venue_tex}" if role else venue_tex
            if note:
                line += f" ({latex_escape(note)})"
            if len(years) > 1:
                line += " (also " + ", ".join(str(y) for y in years[1:]) + ")"
            rows.append((-(years[0] if years else 0), idx, years[0] if years else "", line))
        if not rows:
            continue
        rows.sort()
        out.append(f"\\cvgroup{{{heading}}}")
        out.append("\\begin{cvdated}")
        for _, _, year, line in rows:
            out.append(f"    \\item[{year}] {line}")
        out.append("\\end{cvdated}")
    return "\n".join(out)


def generate_talks_section(talks_data):
    talks = _sort_talks_list(list(talks_data.get("talks", [])))
    lines = []
    for t in talks:
        title = t.get("title", "")
        talk_type = (t.get("type") or "").strip()
        venue = t.get("venue", "")
        location = (t.get("location") or "").strip()
        month_label = _month_num_to_label(t.get("month_num"))
        year = t.get("year", "")
        note = (t.get("note") or "").strip()
        links = t.get("links") or []

        title_esc = latex_escape(title)
        link_parts = []
        for link in links:
            url = (link.get("url") or "").strip()
            label = (link.get("label") or "").strip()
            if url and label:
                link_parts.append(
                    f"\\href{{{latex_escape_url(url)}}}{{{latex_escape(label)}}}"
                )
        if link_parts:
            title_line = f"\\textit{{{title_esc}}} - " + ", ".join(link_parts)
        else:
            title_line = f"\\textit{{{title_esc}}}"

        if talk_type and _is_true(t.get("highlighted", False)):
            type_tex = f"\\textbf{{{latex_escape(talk_type)}}}"
        elif talk_type:
            type_tex = latex_escape(talk_type)
        else:
            type_tex = ""

        loc_tex = latex_escape(location) if location else ""
        meta_parts = []
        if type_tex:
            meta_parts.append(type_tex)
        meta_parts.append(latex_escape(venue))
        if loc_tex:
            meta_parts.append(loc_tex)
        if month_label:
            meta_parts.append(latex_escape(month_label))
        if year != "" and year is not None:
            meta_parts.append(str(year))
        meta_line = ", ".join(meta_parts)
        if note:
            meta_line += f" — {latex_escape(note)}"

        lines.append(f"    \\item {title_line}\\\\\n    {meta_line}")
    return "\n".join(lines)


def generate_artifacts_section(artifacts_data):
    artifacts = artifacts_data.get("artifacts", [])
    lines = []
    for a in artifacts:
        name = latex_escape(a["name"])
        family = a.get("family", "")
        audience = a.get("audience", "")
        evolution = a.get("evolution", "")
        duration = a.get("duration", "")
        contribution = a.get("contribution", "")
        url = a.get("url", "")
        desc = latex_escape(a.get("description", ""))
        lines.append(f"\\item \\textbf{{{name}}} -- {desc}\\newline")
        lines.append(
            f"{{\\small \\textit{{Family}}: {family}; \\textit{{Audience}}: {audience}; "
            f"\\textit{{Evolution}}: {evolution}; \\textit{{Duration}}: {duration}; "
            f"\\textit{{Contribution}}: {contribution}; {{\\pubLinkStyle \\url{{{latex_escape_url(url)}}}}}}}"
        )
    return "\n".join(lines)


def generate_awards_section(awards_data):
    awards = awards_data.get("awards", [])
    lines = []
    for a in awards:
        title_tex = f"\\textbf{{{latex_escape(a.get('title', ''))}}}"
        venue = a.get("venue", "")
        url = (a.get("url") or "").strip()
        venue_tex = f"\\href{{{latex_escape_url(url)}}}{{{latex_escape(venue)}}}" if url else latex_escape(venue)
        line = f"{title_tex}, {venue_tex}"

        program = (a.get("program") or "").strip()
        if program:
            program_url = (a.get("program_url") or "").strip()
            if program_url:
                line += f" \\href{{{latex_escape_url(program_url)}}}{{({latex_escape(program)})}}"
            else:
                line += f" ({latex_escape(program)})"

        if _is_true(a.get("display_year", False)) and a.get("year") not in (None, ""):
            line += f" ({a['year']})"

        description = (a.get("description") or "").strip()
        if description:
            line += f" — {latex_escape(description)}"

        lines.append(f"    \\item {line}")
    return "\n".join(lines)


def _url_from_note(item):
    note = (item.get("note") or "").strip()
    return note if note.startswith("http") else ""


def generate_outreach_interviews(interviews_data):
    lines = []
    for i in interviews_data.get("interviews", []):
        text = f"\\textit{{{latex_escape(i['title'])}}}, {format_authors(i.get('authors', ''))}, {i.get('year', '')}"
        url = _url_from_note(i)
        if url:
            text += f" {{\\pubLinkStyle \\href{{{latex_escape_url(url)}}}{{Link}}}}"
        lines.append(f"    \\item {text}")
    return "\n".join(lines)


def generate_outreach_press(pub):
    lines = []
    for p in pub.get("press", []):
        venue = p.get("venue", "")
        if p.get("journal") and p.get("journal") != venue:
            venue = f"{venue} (republished in {p['journal']})"
        text = f"\\textit{{{latex_escape(p['title'])}}}"
        if p.get("authors"):
            text += f", {format_authors(p['authors'])}"
        text += f", {latex_escape(venue)}, {p.get('year', '')}"
        note = (p.get("note") or "").strip()
        if note and not note.startswith("http"):
            text += f" -- {latex_escape(note.removeprefix('Notes:').strip())}"
        links = []
        for link in p.get("links") or []:
            if link.get("url"):
                links.append(f"\\href{{{latex_escape_url(link['url'])}}}{{{latex_escape(_link_label(link.get('label'))) or 'Link'}}}")
        if links:
            text += " {\\pubLinkStyle " + " $\\cdot$ ".join(links) + "}"
        lines.append(f"    \\item {text}")
    return "\n".join(lines)


def main():
    os.chdir(REPO_ROOT)
    pub = load_yaml("publications")
    service = load_yaml("service")
    talks_data = load_yaml("talks")
    artifacts_data = load_yaml("artifacts")
    interviews_data = load_yaml("interviews")
    awards_data = load_yaml("awards")
    supervision_data = load_yaml("supervision")

    # Generate cv.bib
    bib_content = generate_bib(pub=pub, interviews=interviews_data)
    with open(OUT_BIB_PATH, "w", encoding="utf-8") as f:
        f.write(bib_content)
    print(f"Wrote {OUT_BIB_PATH}")

    # Placeholders for skeleton
    replacements = {
        "{{PUBLICATIONS_SECTION}}": generate_publications_section(pub),
        "{{SERVICE_SECTION}}": generate_service_section(service),
        "{{OUTREACH_TALKS}}": generate_talks_section(talks_data),
        "{{ARTIFACTS_SECTION}}": generate_artifacts_section(artifacts_data),
        "{{AWARDS_SECTION}}": generate_awards_section(awards_data),
        "{{SUPERVISION_SECTION}}": generate_supervision_section(
            supervision_data,
            known_keys={p["bib_key"] for p in pub.get("papers", []) + pub.get("theses", [])},
        ),
        "{{OUTREACH_INTERVIEWS}}": generate_outreach_interviews(interviews_data),
        "{{OUTREACH_PRESS}}": generate_outreach_press(pub),
    }

    with open(SKELETON_PATH, encoding="utf-8") as f:
        tex = f.read()
    for placeholder, value in replacements.items():
        tex = tex.replace(placeholder, value)
    tex = resolve_pub_refs(tex, compute_pub_labels(pub))
    with open(OUT_TEX_PATH, "w", encoding="utf-8") as f:
        f.write(tex)
    print(f"Wrote {OUT_TEX_PATH}")


if __name__ == "__main__":
    main()
