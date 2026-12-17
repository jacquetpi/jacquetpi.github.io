# Pierre website

A minimal personal/academic site built with [Hugo](https://gohugo.io/).

- **Home**: CV-style page (intro, selected publications, teaching, talks, service, bio).
- **Blog**: List of articles and individual posts.
- **Publications**: Full list of papers, press, and theses (data-driven from `data/publications.yaml`).
- **Talks**: Full list of talks (data-driven from `data/talks.yaml`); selected talks on home.
- **Teaching**: Full list of courses (data-driven from `data/teaching.yaml`); selected courses on home.
- **Service**: Full list (data-driven from `data/service.yaml`); committees and reviews in nested list style on home and `/service/`.

[Live site](https://jacquetpi.github.io)

---

## Build (compile)

**Prerequisites:** [Hugo](https://gohugo.io/installation/) (extended not required; CI is pinned to v0.165.0).

```bash
hugo --minify
```

Output is in `public/`. To preview locally:

```bash
hugo server
```

Then open http://localhost:1313 .

**GitHub Pages (this repo):** A workflow in [.github/workflows/hugo.yaml](.github/workflows/hugo.yaml) builds and deploys on push to `master`. Set **Settings → Pages → Build and deployment → Source** to **GitHub Actions**. Then the workflow's `public/` artifact is published.

---

## Maintainability

### Adding a blog post (article)

1. Create a new file under `content/blog/` with a `.md` extension, e.g. `content/blog/2025-02-19_my-post.md`.

2. Add front matter and body (Markdown and/or HTML):

   ```yaml
   ---
   title: "My post title"
   date: 2025-02-19
   summary: "Short line shown on the blog list (optional)"
   ---

   Your content here. You can use **Markdown** or raw HTML.
   ```

3. Rebuild with `hugo --minify`. The post will appear on the blog list and at `/blog/<slug>/`, where the slug is the post title in URL form (e.g. a post titled "Distributed systems conferences" is at `/blog/distributed-systems-conferences/`). Posts published before the move from `/articles/<slug>.html/` keep that old URL as a redirect via `aliases` in their front matter.

**Dashboard-style post:** To attach the environmental impact dashboard script to a post, name the file `dashboard.md` (or duplicate the conditional in `layouts/blog/single.html` for another filename).

### Adding or editing publications

All publications (papers, press, theses) live in **`data/publications.yaml`**.

- **Papers:** Append or edit entries under `papers:`. Use `selected: true` to show the item in the “Selected Publications” block on the home page. Use full first names in `authors`; the site abbreviates for display (e.g. P. Jacquet) and underlines the site author. Optional `abbr` is the venue abbreviation in parentheses (e.g. `CCGrid`). Optional `keynote: true` adds the same bold + dotted underline title styling as keynote talks (on both home and `/publications/`; non-home pages use `blog.css`). Every entry with a `bib_key` also gets a `[BibTeX]` toggle on the site that shows and copies a plain BibTeX snippet for the publication. Optional `abstract` (plain text) adds an `[Abstract]` toggle right after the first `[Paper]`-labelled link in the links row (before remaining links and `[BibTeX]`). Example:

  ```yaml
  - title: "Paper title"
    authors: "Pierre Jacquet, Co-author"
    venue: "Full venue name"
    abbr: "SHORT"
    year: 2026
    selected: true
    links:
      - label: "[Paper]"
        url: "https://..."
      - label: "[Code]"
        url: "https://..."
  ```

- **Press:** Same idea under `press:` (no `abbr` needed).
- **Theses:** Under `theses:` with `venue` e.g. `"Ph.D. Thesis"` or `"Master Thesis"`.

Then run `hugo --minify` again. The home page and the `/publications/` page both read from this file.

### Adding or editing talks

All talks live in **`data/talks.yaml`**. Use `selected: true` to show a talk in the “Selected Talks” block on the home page.

- **Fields:** `title`, `venue`, `type`, `year`; optional `location`, `month_num` (1-12), `note` (e.g. "Poster"), `links` (list of `label`/`url`), `highlighted` (default `false`). Any number of links is shown as `Title ~ Link1, Link2, …`. If `highlighted: true`, the talk `type` is shown in **bold** with a **dotted underline** on the site and in **bold** in the PDF CV.
- **Order:** Talks are listed by **year** then **month_num** (newest first; unknown month sorts after known months in the same year). Same year/month keeps the order of entries in the file.
- Example:

  ```yaml
  talks:
    - title: "Talk title"
      venue: "Event name"
      location: "City or institution"
      type: "Invited talk"
      highlighted: false
      year: 2025
      month_num: 4
      selected: true
      links:
        - label: "Slides"
          url: "https://..."
  ```

Then run `hugo --minify`. The home page and `/talks/` read from this file.

### Adding or editing teaching (courses)

All courses live in **`data/teaching.yaml`**. Use `selected: true` to show a course in the “Teaching” block on the home page.

- **Fields:** `title`, `institution`, `period` (e.g. "2025/26" or "2022/23, 2023/24"), `selected`.
- Example:

  ```yaml
  courses:
    - title: "Course name"
      institution: "University name"
      period: "2025/26"
      selected: true
  ```

Then run `hugo --minify`. The home page and `/teaching/` read from this file.

### Adding or editing service

All service entries (committees, reviews, etc.) live in **`data/service.yaml`** as a flat `entries:` list. Entries are grouped automatically into display categories by **`domain`** + **`role_group`** (e.g. “Conference - PC Member”, “Journal - Reviewer”, “Organization”), rendered as a nested list. **On the home page, only entries with `selected: true` are shown** (max 5 per resulting category); the full list is at `/service/`.

- **Required fields:** `domain` (`conference` | `journal` | `journal/conference` | `organization`), `role_type` (display label, e.g. "PC Member"), `role_group` (grouping key, e.g. `pc_member`), `venue` (display name).
- **Optional fields:** `url` (venue link), `year` (single year) or `years` (list, renders as "2025, 2027"), `month_num` (1-12, RSS dating), `role_prefix` (text shown before the venue, e.g. "Web Chair"), `note` (rendered in parentheses, e.g. "Workshop"), `sub_reviewing` (informational flag only), `selected` (show on home page). Set **`displayed_on_site: false`** on an entry to show it only in the generated LaTeX CV, not on the website.
- Example:

  ```yaml
  entries:
    - domain: "conference"
      role_type: "PC Member"
      role_group: "pc_member"
      venue: "IEEE/IFIP DSN"
      url: "https://..."
      year: 2026
      month_num: 6
      selected: true
    - domain: "conference"
      role_type: "General Chair"
      role_group: "general_chair"
      role_prefix: "Web Chair"
      venue: "INFRASTRUCTURE"
      url: "https://..."
      note: "Workshop"
      years: [2025, 2027]
  ```

Then run `hugo --minify`. The home page shows selected entries (max 5 per category); `/service/` shows the full nested list.

### Adding or editing awards

All awards and distinctions live in **`data/awards.yaml`**. They render in the generated LaTeX CV (`Awards` section), on the `/blog/timeline/` page (green "Awards" lane), and in the RSS feed.

- **Fields:** `title`, `venue`, `year` (required). Optional `url` (link on the venue), `program` + `program_url` (extra text in parentheses, e.g. a fellowship program), `display_year: true` (renders `(<year>)` after the venue), `description` (text after the em dash), `month_num` (1-12, timeline/RSS dating). Order in the CV follows the file order.
- Example:

  ```yaml
  awards:
    - title: "Travel grant"
      venue: "EuroSys 2026"
      url: "https://example.org/grants"
      description: "awarded to present on main track"
      year: 2026
      month_num: 3
  ```

Then run `python3 scripts/generate_cv.py` for the CV and `hugo --minify` for the site.

### LaTeX CV (PDF)

A LaTeX CV is generated from the same data and served at **`/cv/cv.pdf`** (and sources at `/cv/cv.tex`, `/cv/cv.bib`). The generator script **`scripts/generate_cv.py`** reads `data/publications.yaml`, `data/interviews.yaml`, `data/service.yaml`, `data/talks.yaml`, `data/artifacts.yaml`, `data/awards.yaml`, and `data/supervision.yaml`, then fills the skeleton **`latex/cv_skeleton.tex`** and writes **`latex/cv.tex`** (plus **`latex/cv.bib`**, published as a bibliography; the PDF itself no longer uses BibTeX). The layout uses the [Awesome-CV](https://github.com/posquit0/Awesome-CV) template, vendored as `latex/awesome-cv-pj.cls` (LPPL, see its header for local changes). The skeleton overrides its fonts (Latin Modern, as in the former moderncv CV) and its header (`\makeheader`). CI builds the PDF and copies it (with the generated `.tex` and `.bib`) into `public/cv/` on deploy.

- **To regenerate locally:** `pip install -r scripts/requirements.txt` then `python3 scripts/generate_cv.py`. Build with `cd latex && latexmk -lualatex cv.tex` (LuaLaTeX is required by the template). Run tests: `pytest scripts/test_generate_cv.py -v`.
- **Publications:** Use `bib_key`, `entry_type` (`journal` or `conference`), `section_cv` (`main` or `workshop`), and optional `doi`, `pages`, `publisher` (default IEEE) in `data/publications.yaml`; order in the CV follows the file order. Theses use optional `thesis_type` (`phd` or `masters`) for the bib entry type. In the CV, papers are grouped as journals (J1…), conferences (C1…), workshops (W1…) and theses (T1…), each followed by clickable DOI / HAL / code links built from `doi` and `links`. Work-experience text in the skeleton can cite a paper with `\ref{pub:<bib_key>}`, which prints its label (e.g. C3).
- **Co-supervision:** `data/supervision.yaml` lists students (`name`, `level`: phd | master | intern | other, `institution`, `period`, `share`, `papers` as bib_keys, `topic`, `description`), rendered in the *Co-Supervision & Co-Mentoring* section grouped by level.
- **Service:** in the CV, entries are shown as three dated lists, most recent first: *Committees* (conference `pc_member`, `pc_chair`, `artifact_pc_member`, `artifact_chair`, `general_chair`), *Reviewing* (`reviewer`, `sub_reviewer`, `editor`; shown as "Conference reviewer", "Journal reviewer" or "Sub-reviewer") and *Organization*. The role shown is `role_prefix` if set, else `role_type`; for organization entries a `note` such as "session chair" is used as the role. With `years`, the latest year is the date and the others are listed as "(also …)". `sub_reviewing: true` is an informational flag only (the website groups sub-reviewing entries via `role_group`).
- **Interviews:** `data/interviews.yaml` (each entry: `bib_key`, `title`, `authors`, `year`, optional `note` for URL or text).
- **Artifacts:** `data/artifacts.yaml` (each entry: `name`, `family`, `audience`, `evolution`, `duration`, `contribution`, `url`, `description`).

### RSS feed

`/feed.xml` aggregates **blog posts** (`content/blog/`) and all data-driven entries (publications, talks, teaching, service, interviews, artifacts, awards), sorted newest first. Future-dated entries are excluded until their date has passed, so items appear in readers exactly once (requires git history; CI builds with `fetch-depth: 0`).

### Changing site metadata

- **Site params** (profile image, credit, GitHub/Scholar/LinkedIn): `hugo.yaml` → `params`.
- **Last-updated footer:** the home page shows a "Last updated" date derived from git commit dates (`enableGitInfo: true`).
- **Favicons:** Put favicon files in `static/resources/favicon/` (paths are already referenced in `layouts/partials/head.html`).
- **Styles:** `static/resources/css/cv.css` (home) and `static/resources/css/blog.css` (blog and publications).

### Project layout (reference)

| Path | Role |
|------|------|
| `hugo.yaml` | Base URL, permalinks, params |
| `content/_index.md` | Home page content (intro) |
| `content/blog/*.md` | Blog posts |
| `content/publications/_index.md` | Publications section (body unused; list is data-driven) |
| `content/talks/_index.md` | Talks section (body unused; list is data-driven) |
| `content/teaching/_index.md` | Teaching section (body unused; list is data-driven) |
| `content/service/_index.md` | Service section (body unused; list is data-driven) |
| `data/publications.yaml` | Single source for all publications |
| `data/talks.yaml` | Single source for all talks |
| `data/teaching.yaml` | Single source for all teaching/courses |
| `data/service.yaml` | Single source for service (flat `entries:` list); `displayed_on_site: false` hides entry on site but keeps it in CV |
| `data/interviews.yaml` | Interviews (for CV bib and outreach section) |
| `data/artifacts.yaml` | Research artifacts (for CV “Research artifacts” section) |
| `data/awards.yaml` | Awards and distinctions (CV “Distinctions” section, `/blog/timeline/`, RSS feed) |
| `data/reject.yaml` | Submission history for the `/blog/bad-stats/` page: one entry per paper (`paper` id, optional `accepted_as` bib_key, `rejections` list of `{ venue, year }`, year optional). Acceptances are counted from `data/publications.yaml`; a build warning flags an `accepted_as` that is not a known bib_key. Rendered by the `reject-stats` shortcode (totals, acceptance rate, per year, per venue) |
| `content/blog/bad-stats.md` | “Reject stats and other important metrics” page: Erdős and Turing numbers, Ha-index (`ha-index` shortcode, from height) and rejection stats |
| `latex/cv_skeleton.tex` | LaTeX CV template with placeholders; filled by `scripts/generate_cv.py` |
| `scripts/generate_cv.py` | Generates `latex/cv.tex` and `latex/cv.bib` from data/*.yaml |
| `scripts/test_generate_cv.py` | Pytest tests for the CV generator |
| `layouts/index.html` | Home (CV) layout |
| `layouts/404.html` | Custom 404 page (served automatically by GitHub Pages) |
| `layouts/index.feed.xml` | RSS feed template (blog posts + data files) |
| `layouts/blog/list.html`, `single.html` | Blog list and post layout |
| `layouts/publications/list.html` | Publications page layout |
| `layouts/talks/list.html` | Talks page layout |
| `layouts/teaching/list.html` | Teaching page layout |
| `layouts/service/list.html` | Service page layout (same nested list style) |
| `layouts/partials/` | Shared head, sidebars, publication/talk/teaching/service entry |
| `static/resources/` | CSS, JS, favicons (served as `/resources/...`) |
