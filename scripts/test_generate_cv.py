"""
Tests for generate_cv.py (same folder).
Run from repo root: pytest scripts/test_generate_cv.py -v
"""
import sys
from pathlib import Path

_scripts_dir = Path(__file__).resolve().parent
if str(_scripts_dir) not in sys.path:
    sys.path.insert(0, str(_scripts_dir))
import generate_cv as gen


# --- latex_escape ---


def test_latex_escape_empty():
    assert gen.latex_escape("") == ""
    assert gen.latex_escape(None) is None


def test_latex_escape_special_chars():
    assert "\\&" in gen.latex_escape("a & b")
    assert "\\%" in gen.latex_escape("50%")
    assert "\\#" in gen.latex_escape("#tag")
    assert "\\_" in gen.latex_escape("a_b")


def test_latex_escape_accents():
    assert "{\\'e}" in gen.latex_escape("café")
    assert "{\\`e}" in gen.latex_escape("è")
    assert "{\\c c}" in gen.latex_escape("ça")


def test_latex_escape_math_and_verbatim_chars():
    assert "\\$" in gen.latex_escape("a $ b")
    assert "\\textasciitilde{}" in gen.latex_escape("a ~ b")
    assert "\\textasciicircum{}" in gen.latex_escape("a ^ b")


# --- bib_author ---


def test_bib_author_bolds_pierre_first():
    s = "Pierre Jacquet, Camille Coti, and Romain Rouvoy"
    out = gen.bib_author(s)
    assert "\\textbf{Jacquet}, \\textbf{Pierre}" in out
    assert "Camille Coti" in out


def test_bib_author_bolds_pierre_not_first():
    s = "Alice A, Pierre Jacquet, and Bob B"
    out = gen.bib_author(s)
    assert "\\textbf{Jacquet}, \\textbf{Pierre}" in out
    assert "Alice A" in out and "Bob B" in out


def test_bib_author_bolds_p_dot_jacquet():
    out = gen.bib_author("P. Jacquet, Other Author")
    assert "\\textbf{Jacquet}, \\textbf{Pierre}" in out


def test_bib_author_no_bold_when_disabled():
    out = gen.bib_author("Pierre Jacquet, Other", bold_me=False)
    assert "\\textbf" not in out
    assert "Pierre Jacquet" in out


def test_bib_author_empty():
    assert gen.bib_author("") == ""


def test_bib_author_strips_and_from_parts():
    out = gen.bib_author("A, B, and C")
    assert " and and " not in out
    assert out == "A and B and C"


def test_bib_author_keeps_names_starting_with_and():
    # lstrip("and ") would mangle "Andrea" -> "rea"; a word-boundary sub must not.
    out = gen.bib_author("Andrea Smith, Daniel Doe")
    assert "Andrea Smith" in out
    assert "Daniel Doe" in out


# --- format_venue_red ---


def test_format_venue_red_with_abbr():
    out = gen.format_venue_red("European Conference on X", "EuroSys")
    assert "EuroSys" in out
    assert "red" in out or "textcolor" in out.lower()


def test_format_venue_red_no_abbr():
    out = gen.format_venue_red("Some Venue", "")
    assert "Some Venue" in out


# --- generate_bib: publisher from data ---


def test_generate_bib_publisher_from_data():
    pub = {
        "papers": [
            {
                "bib_key": "testacm",
                "title": "Test",
                "authors": "Pierre Jacquet",
                "venue": "ACM Conf",
                "year": 2025,
                "entry_type": "conference",
                "publisher": "ACM",
            },
            {
                "bib_key": "testieee",
                "title": "Test IEEE",
                "authors": "Pierre Jacquet",
                "venue": "IEEE Conf",
                "year": 2025,
                "entry_type": "conference",
            },
        ],
        "press": [],
        "theses": [],
    }
    interviews = {"interviews": []}
    bib = gen.generate_bib(pub=pub, interviews=interviews)
    assert "PUBLISHER = {ACM}" in bib
    assert "PUBLISHER = {IEEE}" in bib


# --- generate_bib: thesis_type from data ---


def test_generate_bib_thesis_type_phd():
    pub = {
        "papers": [],
        "press": [],
        "theses": [
            {
                "bib_key": "phd",
                "title": "My PhD",
                "school": "Univ",
                "year": 2024,
                "thesis_type": "phd",
            }
        ],
    }
    bib = gen.generate_bib(pub=pub, interviews={"interviews": []})
    assert "@phdthesis{phd" in bib


def test_generate_bib_thesis_type_masters():
    pub = {
        "papers": [],
        "press": [],
        "theses": [
            {
                "bib_key": "ms",
                "title": "My Masters",
                "school": "Univ",
                "year": 2022,
                "thesis_type": "masters",
            }
        ],
    }
    bib = gen.generate_bib(pub=pub, interviews={"interviews": []})
    assert "@mastersthesis{ms" in bib


# --- generate_service_section: three dated groups ---


def test_generate_service_groups_in_order():
    service = {"entries": [
        {"domain": "organization", "role_type": "Volunteer", "role_group": "volunteer", "venue": "IEEE ICC",
         "year": 2025, "note": "guide, session chair"},
        {"domain": "journal", "role_type": "Reviewer", "role_group": "reviewer", "venue": "Journal A", "year": 2026},
        {"domain": "conference", "role_type": "PC Member", "role_group": "pc_member", "venue": "Conf", "year": 2026},
    ]}
    out = gen.generate_service_section(service)
    assert out.index("\\cvgroup{Committees}") < out.index("\\cvgroup{Reviewing}") < out.index("\\cvgroup{Organization}")
    assert "\\item[2026] PC Member, Conf" in out
    assert "\\item[2026] Journal reviewer, Journal A" in out
    assert "\\item[2025] Guide, session chair, IEEE ICC" in out


def test_generate_service_reviewer_kinds():
    service = {"entries": [
        {"domain": "conference", "role_type": "Reviewer", "role_group": "reviewer", "venue": "GreenNet Workshop", "year": 2025},
        {"domain": "journal/conference", "role_type": "Sub-reviewer", "role_group": "sub_reviewer",
         "venue": "IEEE Internet Computing", "year": 2024, "sub_reviewing": True},
    ]}
    out = gen.generate_service_section(service)
    assert "\\item[2025] Conference reviewer, GreenNet Workshop" in out
    assert "\\item[2024] Sub-reviewer, IEEE Internet Computing" in out
    assert "Committees" not in out


def test_generate_service_sorted_most_recent_first_stable():
    service = {"entries": [
        {"domain": "journal", "role_group": "reviewer", "venue": "Old", "year": 2023},
        {"domain": "journal", "role_group": "reviewer", "venue": "NewA", "year": 2026},
        {"domain": "journal", "role_group": "reviewer", "venue": "NewB", "year": 2026},
    ]}
    out = gen.generate_service_section(service)
    assert out.index("NewA") < out.index("NewB") < out.index("Old")


def test_generate_service_years_list_link_note_and_prefix():
    service = {"entries": [
        {"domain": "conference", "role_type": "General Chair", "role_group": "general_chair", "role_prefix": "Web Chair",
         "venue": "INFRASTRUCTURE", "note": "Workshop", "url": "https://x.example", "years": [2025, 2027]},
    ]}
    out = gen.generate_service_section(service)
    assert "\\item[2027] Web Chair, \\href{https://x.example}{INFRASTRUCTURE} (Workshop) (also 2025)" in out


def test_generate_service_role_type_legacy_group():
    """role_group may be omitted: it falls back to a normalized role_type."""
    service = {"entries": [{"domain": "conference", "role_type": "PC Member", "venue": "V", "year": 2025}]}
    out = gen.generate_service_section(service)
    assert "\\item[2025] PC Member, V" in out


def test_generate_service_empty():
    assert gen.generate_service_section({"entries": []}) == ""


# --- generate_talks_section: location as-is ---


def test_generate_talks_location_from_data():
    """Location is taken from data (no shortening); it may be LaTeX-escaped in output."""
    talks_data = {
        "talks": [
            {
                "title": "A Talk",
                "venue": "A Venue",
                "location": "Montréal, Canada",
                "year": 2025,
            }
        ]
    }
    out = gen.generate_talks_section(talks_data)
    assert "Canada" in out and "2025" in out
    assert "Montr" in out  # Montréal may appear as Montr{\'e}al


def test_generate_talks_location_other():
    talks_data = {
        "talks": [
            {
                "title": "A Talk",
                "venue": "A Venue",
                "location": "Sundvolden, Norway",
                "year": 2022,
            }
        ]
    }
    out = gen.generate_talks_section(talks_data)
    assert "Sundvolden, Norway" in out


def test_generate_talks_two_lines_highlighted_and_links():
    talks_data = {
        "talks": [
            {
                "title": "My Talk",
                "type": "Invited talk",
                "highlighted": True,
                "venue": "Conf",
                "location": "Paris, France",
                "year": 2025,
                "month_num": 6,
                "links": [
                    {"label": "Slides", "url": "https://x.example/s.pdf"},
                    {"label": "Video", "url": "https://x.example/v"},
                ],
            }
        ]
    }
    out = gen.generate_talks_section(talks_data)
    assert "    \\item " in out
    assert "\\textit{My Talk} - " in out
    assert "\\href{https://x.example/s.pdf}{Slides}" in out
    assert "\\textbf{Invited talk}" in out
    assert "Conf, Paris, France, June, 2025" in out


def test_generate_talks_keynote_not_bold_without_highlighted():
    talks_data = {
        "talks": [
            {
                "title": "My Keynote",
                "type": "Keynote",
                "venue": "Conf",
                "location": "Paris, France",
                "year": 2025,
            }
        ]
    }
    out = gen.generate_talks_section(talks_data)
    assert "\\textbf{Keynote}" not in out
    assert "Keynote, Conf, Paris, France, 2025" in out


def test_generate_talks_includes_month_in_meta_line():
    talks_data = {
        "talks": [
            {
                "title": "T",
                "venue": "Venue",
                "location": "Here",
                "year": 2025,
                "month_num": 11,
            }
        ]
    }
    out = gen.generate_talks_section(talks_data)
    assert "November" in out
    assert "Venue, Here, November, 2025" in out


def test_generate_talks_sorted_by_year_month_preserves_tie_order():
    talks_data = {
        "talks": [
            {"title": "AprilTalk", "venue": "V", "year": 2025, "month_num": 4},
            {"title": "OctoberTalk", "venue": "V", "year": 2025, "month_num": 10},
            {"title": "JuneA", "venue": "V", "year": 2024, "month_num": 6},
            {"title": "JuneB", "venue": "V", "year": 2024, "month_num": 6},
        ]
    }
    out = gen.generate_talks_section(talks_data)
    assert out.index("OctoberTalk") < out.index("AprilTalk")
    assert out.index("AprilTalk") < out.index("JuneA")
    assert out.index("JuneA") < out.index("JuneB")


# --- latex_escape_url ---


def test_latex_escape_url():
    assert "\\%" in gen.latex_escape_url("https://x.com?a=1%20b")
    assert "\\#" in gen.latex_escape_url("https://x.com#anchor")


# --- get_first_link_url ---


def test_get_first_link_url():
    links = [{"label": "Paper", "url": "https://a"}, {"label": "Code", "url": "https://b"}]
    assert gen.get_first_link_url(links) == "https://a"
    assert gen.get_first_link_url(links, "Code") == "https://b"
    assert gen.get_first_link_url([]) is None


# --- generate_awards_section ---


def test_generate_awards_basic_with_url_and_description():
    awards_data = {
        "awards": [
            {
                "title": "Travel grant",
                "venue": "EuroSys 2026",
                "url": "https://2026.eurosys.org/grants.html",
                "description": "awarded to present on main track",
                "year": 2026,
                "month_num": 3,
            }
        ]
    }
    out = gen.generate_awards_section(awards_data)
    assert out == "    \\item \\textbf{Travel grant}, \\href{https://2026.eurosys.org/grants.html}{EuroSys 2026} — awarded to present on main track"


def test_generate_awards_display_year_suffix():
    awards_data = {
        "awards": [
            {
                "title": "Best Contribution Award",
                "venue": "IBM Master the Mainframe",
                "url": "https://community.ibm.com/x",
                "display_year": True,
                "description": "international innovation competition with 25,000 participants",
                "year": 2020,
            }
        ]
    }
    out = gen.generate_awards_section(awards_data)
    assert "{IBM Master the Mainframe} (2020) —" in out


def test_generate_awards_no_display_year_by_default():
    awards_data = {"awards": [{"title": "Early Career grant", "venue": "SC 2026", "year": 2026}]}
    out = gen.generate_awards_section(awards_data)
    assert "(2026)" not in out


def test_generate_awards_program_with_its_own_url():
    awards_data = {
        "awards": [
            {
                "title": "24-month scholarship",
                "venue": "ÉTS Montréal",
                "program": "MITACS Elevate program",
                "program_url": "https://www.mitacs.ca/our-programs/elevate/",
                "description": "awarded after an application to an excellence fellowship",
                "year": 2024,
            }
        ]
    }
    out = gen.generate_awards_section(awards_data)
    assert "\\href{https://www.mitacs.ca/our-programs/elevate/}{(MITACS Elevate program)}" in out
    assert "ÉTS Montréal \\href" in out or "{\\'E}TS Montr{\\'e}al \\href" in out


def test_generate_awards_venue_without_url_is_plain():
    awards_data = {"awards": [{"title": "Jury Prize", "venue": "Local Event", "year": 2019}]}
    out = gen.generate_awards_section(awards_data)
    assert out.startswith("    \\item \\textbf{Jury Prize}, Local Event")
    assert "\\href" not in out


def test_generate_awards_escapes_special_characters():
    awards_data = {"awards": [{"title": "Award #1 & co", "venue": "V_2020", "year": 2020}]}
    out = gen.generate_awards_section(awards_data)
    assert "Award \\#1 \\& co" in out
    assert "V\\_2020" in out


def test_generate_awards_order_follows_file_order():
    awards_data = {
        "awards": [
            {"title": "Newer", "venue": "V", "year": 2026},
            {"title": "Older", "venue": "V", "year": 2019},
        ]
    }
    out = gen.generate_awards_section(awards_data)
    assert out.index("Newer") < out.index("Older")


def test_generate_awards_one_item_per_award():
    awards_data = {
        "awards": [
            {"title": "A", "venue": "V1", "year": 2026},
            {"title": "B", "venue": "V2", "year": 2025},
        ]
    }
    out = gen.generate_awards_section(awards_data)
    assert out.count("\\item ") == 2


def test_generate_awards_empty():
    assert gen.generate_awards_section({"awards": []}) == ""
    assert gen.generate_awards_section({}) == ""


def test_generate_pub_links_doi_hal_code():
    out = gen.generate_pub_links({
        "doi": "10.1109/X.1",
        "links": [
            {"label": "[Paper]", "url": "https://hal.science/hal-0123"},
            {"label": "[Code]", "url": "https://github.com/a/b"},
        ],
    })
    assert "\\href{https://doi.org/10.1109/X.1}{DOI: 10.1109/X.1}" in out
    assert "\\href{https://hal.science/hal-0123}{HAL: hal-0123}" in out
    assert "\\href{https://github.com/a/b}{Code}" in out
    assert " $\\cdot$ " in out


def test_generate_pub_links_empty():
    assert gen.generate_pub_links({}) == ""


def test_generate_publications_section_groups_and_labels():
    pub = {
        "papers": [
            {"bib_key": "j1", "section_cv": "main", "entry_type": "journal", "title": "TJ", "venue": "Journal",
             "abbr": "TCC", "year": 2026, "authors": "Pierre Jacquet and A B"},
            {"bib_key": "c1", "section_cv": "main", "entry_type": "conference", "title": "TC", "venue": "Conf", "year": 2025},
            {"bib_key": "c2", "section_cv": "main", "title": "TC2", "venue": "Conf", "year": 2024},
            {"bib_key": "w1", "section_cv": "workshop", "title": "TW", "venue": "Ws", "year": 2024},
        ],
        "theses": [{"bib_key": "t1", "title": "Thesis", "school": "Uni", "year": 2024}],
    }
    out = gen.generate_publications_section(pub)
    assert "\\cvpubitem{J1}{pub:j1}\\textit{TJ}" in out
    assert "\\cvpubitem{C2}{pub:c2}" in out
    assert "\\cvpubitem{W1}{pub:w1}" in out
    assert "\\cvpubitem{T1}{pub:t1}" in out
    assert "\\textbf{Journal} (\\textcolor{pubacronym}{\\textit{TCC}}), 2026" in out
    assert "\\underline{Pierre Jacquet} and A B" in out
    assert out.index("Journals") < out.index("Conferences") < out.index("Workshops") < out.index("Theses")


def test_generate_supervision_groups_and_refs():
    out = gen.generate_supervision_section({"students": [
        {"name": "A B", "level": "phd", "institution": "Uni", "period": "2025", "share": "30%",
         "papers": ["k1"], "topic": "Topic", "description": "Desc"},
        {"name": "C D", "level": "unknown"},
    ]})
    assert "\\cvgroup{PhD Students}" in out
    assert "\\textbf{A B}, Uni (publication [\\ref{pub:k1}], 2025, 30\\% supervision)" in out
    assert "\\cvgroup{Other Mentoring}" in out and "C D" in out


def test_generate_supervision_skips_unknown_paper_keys():
    data = {"students": [{"name": "A B", "level": "phd", "papers": ["known", "missing"]}]}
    out = gen.generate_supervision_section(data, known_keys={"known"})
    assert "\\ref{pub:known}" in out
    assert "missing" not in out
    assert "publication [" in out and "publications [" not in out


def test_generate_supervision_no_check_without_known_keys():
    data = {"students": [{"name": "A B", "level": "phd", "papers": ["anything"]}]}
    assert "\\ref{pub:anything}" in gen.generate_supervision_section(data)


def test_generate_outreach_press_includes_authors():
    pub = {"press": [{"title": "T", "authors": "Pierre Jacquet, Thomas Ledoux, and Romain Rouvoy",
                      "venue": "The Conversation", "year": 2023}]}
    out = gen.generate_outreach_press(pub)
    assert "\\textit{T}, \\underline{Pierre Jacquet}, Thomas Ledoux, and Romain Rouvoy, The Conversation, 2023" in out


def test_compute_pub_labels_and_resolve_refs():
    pub = {
        "papers": [
            {"bib_key": "j1", "section_cv": "main", "entry_type": "journal"},
            {"bib_key": "c1", "section_cv": "main", "entry_type": "conference"},
            {"bib_key": "c2", "section_cv": "main"},
            {"bib_key": "w1", "section_cv": "workshop"},
        ],
        "theses": [{"bib_key": "t1"}],
    }
    labels = gen.compute_pub_labels(pub)
    assert labels == {"j1": "J1", "c1": "C1", "c2": "C2", "w1": "W1", "t1": "T1"}
    out = gen.resolve_pub_refs("see [\\ref{pub:c2}, \\ref{pub:j1}] and \\ref{pub:nope}", labels)
    assert out == "see [\\hyperlink{pub:c2}{C2}, \\hyperlink{pub:j1}{J1}] and ??"


def test_labels_match_generated_section():
    pub = {"papers": [{"bib_key": "a", "section_cv": "workshop", "title": "A", "venue": "V", "year": 2024},
                      {"bib_key": "b", "section_cv": "main", "title": "B", "venue": "V", "year": 2025}]}
    section = gen.generate_publications_section(pub)
    for key, label in gen.compute_pub_labels(pub).items():
        assert f"\\cvpubitem{{{label}}}{{pub:{key}}}" in section
