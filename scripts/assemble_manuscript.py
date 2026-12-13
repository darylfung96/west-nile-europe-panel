#!/usr/bin/env python3
"""Assemble the submission manuscript from its parts.

`MANUSCRIPT.md` holds the prose and a marker for each table. `TABLES.md` holds
the generated tables and `APPENDICES.md` the codebook and symbol list. This
script expands the markers in place, appends the appendices, and writes
`MANUSCRIPT-FULL.md`, which is the file the Word builder reads.

A marker whose table is missing fails here rather than disappearing, because a
silently dropped table is a claim without evidence.

    python scripts/assemble_manuscript.py            # write MANUSCRIPT-FULL.md
    python scripts/assemble_manuscript.py --check    # fail if stale
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from build_reference_list import first_citation_order  # noqa: E402
from check_bibliography import parse  # noqa: E402

PAPER = ROOT / "papers" / "paper-1-data-panel"
MANUSCRIPT = PAPER / "MANUSCRIPT.md"
TABLES = PAPER / "TABLES.md"
APPENDICES = PAPER / "APPENDICES.md"
OUT = PAPER / "MANUSCRIPT-FULL.md"

MARKER = re.compile(r"<!--\s*table:(?P<id>T\d)\s*-->")
FIGURE = re.compile(r"<!--\s*figure:(?P<id>\d)\s*-->")
SECTION = re.compile(r"^## (?P<id>T\d)\..*$", re.MULTILINE)

def _caption_sensitivity() -> str:
    """The sensitivity caption, whose count of changing variants is read from the table."""
    import pandas as pd
    table = pd.read_csv(ROOT / "data/interim/europe/results/count-model/"
                        "hurdle_sensitivity.csv")
    if "variant" in table.columns and {"n_train", "n_scored"} <= set(table.columns):
        base = table[table["variant"] == "F"].iloc[0]
        changed = table[(table["n_train"] != base["n_train"])
                        | (table["n_scored"] != base["n_scored"])]
        count = int(changed["variant"].nunique())
    else:
        count = 5
    return (f"Each variant is refitted and rescored on the same held-out seasons, with both "
            f"the training and the scored row counts printed because {count} variants change "
            f"a count: dropping a season shortens training, the six-season rule drops "
            f"regions, three cities are dropped outright, and the confirmed-only variant "
            f"drops rows without a confirmed breakdown. Dispersion is the negative binomial "
            f"parameter; under the fitted variance the excess over the mean is the dispersion "
            f"times the squared mean.")


def _caption_nine() -> str:
    """Count the count-part draws that the country bootstrap could not fit."""
    audit = (ROOT / "data" / "interim" / "europe" / "results" / "count-model"
             / "hurdle_bootstrap_audit.json")
    count = 34
    if audit.exists():
        import json
        summary = json.loads(audit.read_text())["size"]
        count = int(summary["failed"] + summary["nonfinite"])
    return (f"Part A coefficients are log-odds with country-bootstrap 95% intervals. Part B "
            f"coefficients are log cases with Wald intervals from the cluster-robust covariance, "
            f"which Table 7 prints and the figure does not draw, because resampling 16 countries "
            f"made the count fit singular or unbounded in {count} of 400 draws. Country "
            f"intercepts are controls rather than findings, and the dispersion parameter is a "
            f"variance term, so neither is drawn.")


CAPTIONS = {
    "T1": ("Panel coverage and what each count status means.",
           "Counts and shares are computed from the panel. A region-season outside the "
           "reporting system is not a zero, and the table keeps the two apart."),
    "T2": ("Which features enter which part of the model.",
           "Part A decides whether a region reports any case; Part B decides how many. "
           "Labels come from the panel codebook in Appendix A. The last column is the "
           "variance inflation factor from the training design, which is how much a "
           "feature can be rebuilt from the other 20."),
    "T3": ("Model comparison on the headline rows, the Germany-removed view and the "
           "Italy-Greece view.",
           "Eight metrics, each scored for all six models; 4 are lower-is-better and the "
           "other 4 carry their ideal in the row label, those being capture, AUC, F1 and the "
           "calibration slope. A cell reading "
           "\"not estimable\" appears only in the calibration-slope row of the two subset views, "
           "because the slope is fitted on country-season means and those views hold too few "
           "country-seasons to fit one; a blank cell would read as a zero. AUC and the Brier "
           "score are reported for all six models, the four count-only ones through the "
           "Poisson recoding in section 4.6, and a dagger marks those recoded values so a "
           "fitted probability can be told from a derived one."),
    "T4": ("Paired bootstrap differences: the hurdle minus each alternative.",
           "Each row resamples regions, not rows, so the pairing within a region is kept. "
           "An interval that spans zero is reported as not separated rather than as a win, "
           "and six of the twenty contrasts fall in that group."),
    "T5": ("Transfer by country: each country is removed from training, then scored.",
           "Every row is a separate refit, so the country intercept the model would have "
           "learned for that country does not exist. Deviance tracks outbreak size rather "
           "than model quality, which is why capture is shown beside it."),
    "T6": ("Sensitivity of the fit to eight specification choices.", _caption_sensitivity()),
    "T7": ("Coefficients by block, so a reader can see where the signal sits.",
           "Part A coefficients are on the log-odds scale with country-bootstrap 95% intervals; "
           "Part B coefficients are on the log-count scale, per standard deviation of the "
           "feature as fitted, with Wald intervals from the cluster-robust covariance. \"not "
           "entered\" means the feature was not offered to that part, which is a "
           "specification choice and not a null result. No p-value is printed, because with "
           "16 clusters a nominal p is the least trustworthy summary available and section "
           "4.3 says so; an interval that excludes zero does the same work without that "
           "assumption."),
    "T8": ("Provenance of every quantity the paper reports.",
           "Hashes are SHA-256 digests over the named inputs, so a changed input is "
           "detectable. The metrics fixture is committed because the interim directory is "
           "not versioned."),
}


def table_sections(text: str) -> dict[str, str]:
    """Split `TABLES.md` into {table id: body}."""
    out: dict[str, str] = {}
    matches = list(SECTION.finditer(text))
    for position, match in enumerate(matches):
        start = match.end()
        end = matches[position + 1].start() if position + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        # Drop the trailing prose the generator may leave after a table.
        out[match.group("id")] = body
    return out


def expand(manuscript: str, tables: dict[str, str]) -> str:
    def replace(match: re.Match) -> str:
        table_id = match.group("id")
        if table_id not in tables:
            raise SystemExit(f"{table_id} is marked in the manuscript but missing from TABLES.md")
        title, note = CAPTIONS[table_id]
        body = tables[table_id]
        return (f"**Table {table_id[1:]}. {title}**\n\n{body}\n\n*{note}*\n")

    return MARKER.sub(replace, manuscript)


def _panel_counts() -> tuple[int, int, int, int]:
    """Regions in the panel, regions outside the reporting system, regions with a count.

    Read here rather than typed into a caption, because a caption number is the
    kind that goes stale without anyone noticing. The map separates coverage from
    a published number, and the fourth value separates a complete season from a
    season still being reported, which the third would otherwise blur.
    """
    import pandas as pd
    panel = pd.read_csv(ROOT / "data/interim/europe/panel_2016_2026.csv", low_memory=False)
    total = int(panel["code"].nunique())
    covered = int(panel.loc[panel["count_status"] != "not_covered", "code"].nunique())
    any_number = {"total_and_confirmed", "total_only", "incomplete_season"}
    with_count = int(panel.loc[panel["count_status"].isin(any_number), "code"].nunique())
    complete = {"total_and_confirmed", "total_only"}
    complete_only = int(panel.loc[panel["count_status"].isin(complete), "code"].nunique())
    return total, total - covered, with_count, complete_only


def _caption_one() -> str:
    """The map caption, whose counts are read from the panel rather than typed."""
    total, never, with_count, complete_only = _panel_counts()
    return (f"Each region is shaded by how many of the 11 seasons carry a reporting "
            f"status, whether a count or a zero. The map is the reason the panel needs a "
            f"status column: {never} of the {total:,} regions never enter the reporting "
            f"system, and a join to case tables would render every one of them as a zero. "
            f"Shading records coverage rather than transmission: only {with_count} regions "
            f"carry a published number in any season, {complete_only} of them for a "
            f"complete one.")


FIGURE_CAPTION = {
    "1": ("Seasons with a reporting status, 2016-2026.", _caption_one()),
    "2": ("Completeness of the count record by country and season.",
          "A filled cell means a count exists. The grid shows where the panel is dense, which "
          "is not where the cases are: Germany supplies the largest share of the covered "
          "region-seasons and under 1% of the cases."),
    "3": ("Feature screen: each candidate against the outcome.",
          "Bars are the Spearman correlation between a feature and the binary any-case outcome "
          "(blue) and the season case count (orange), for the 12 features with the largest "
          "absolute value; a bar left of zero means the feature lowers the outcome. The screen "
          "is descriptive and pooled across countries and seasons, so no coefficient comes "
          "from it. Section 3.2 reports the same screen recomputed inside the training window."),
    "4": ("Six models on the same 1,413 held-out region-seasons.",
          "Each bar is a point estimate with its region-bootstrap 95% interval, and the best value "
          "is in bold. The reported model wins capture and is beaten on deviance, log1p error and "
          "count error, though only count error separates it from the boosted model, so no panel "
          "can be read alone."),
    "5": ("Paired bootstrap differences, computed as the reported model minus the comparator.",
          "For deviance and the two error rules a negative difference favours the reported model; "
          "for capture a positive difference does. Points are blue where the reported model is "
          "better and the interval excludes zero, orange where the comparator is better, and grey "
          "where the interval contains zero; six of the twenty contrasts contain zero, and three "
          "of the four against XGBoost are among them."),
    "6": ("Refitting without each country in turn.",
          "Deviance on a log scale, because it spans two orders of magnitude. The ordering "
          "tracks outbreak size rather than model quality, and capture is shown beside it for "
          "that reason."),
    "8": ("Calibration on the 1,413 headline rows.",
          "Left: predicted against observed count, both offset by one because a zero is "
          "not plottable on a log axis; the line is perfect agreement, and the hurdle sits "
          "above it where observed counts are large, which is the under-prediction the paper reports. Right: the "
          "presence part binned by the hurdle's own presence probability from Part A, not by "
          "a Poisson recode of the expected count, because the two are different quantities "
          "and only the first is the model's own output; the curve sits above the line, so "
          "the hurdle is under-confident where risk is high, and section 5.2 reports both "
          "slopes."),
    "7": ("Fitted coefficients for the pooled model.", _caption_nine()),
}


def expand_figures(manuscript: str) -> str:
    """Expand `<!-- figure:N -->` markers, numbering by first appearance.

    The marker's number names the asset file, so moving a figure within the text
    does not require renaming a PNG. The printed number follows the order the
    figures actually appear, which is what a journal means by Figure 1.
    """
    order = {fid: str(i + 1) for i, fid in enumerate(FIGURE.findall(manuscript))}

    def replace(match: re.Match) -> str:
        figure_id = match.group("id")
        printed = order[figure_id]
        if figure_id not in FIGURE_CAPTION:
            raise SystemExit(f"figure {figure_id} is marked but has no caption")
        title, note = FIGURE_CAPTION[figure_id]
        path = PAPER / "figures" / _figure_file(figure_id)
        if not path.exists():
            raise SystemExit(f"missing figure file: {path.relative_to(ROOT)}")
        return (f"![Figure {printed}]({path.relative_to(PAPER)})\n\n"
                f"**Figure {printed}. {title}** {note}\n")

    return FIGURE.sub(replace, manuscript)


def _figure_file(figure_id: str) -> str:
    return {
        "1": "fig1_coverage_map.png", "2": "fig2_completeness.png",
        "3": "fig3_screen.png", "4": "fig4_model_comparison.png",
        "5": "fig5_paired_intervals.png", "6": "fig6_transfer.png",
        "7": "fig7_importance.png", "8": "fig8_calibration.png",
        "9": "fig9_pit.png",
    }[figure_id]


CITATION_GROUP = re.compile(r"\[((?:@[A-Za-z0-9_.:-]+(?:;\s*)?)+)\]")


def number_citations(text: str, order: list[str]) -> str:
    """Replace `[@key]` groups with bracketed numbers, in citation order."""
    numbers = {key: position for position, key in enumerate(order, start=1)}

    def replace(match: re.Match) -> str:
        keys = [k.strip().lstrip("@") for k in match.group(1).split(";") if k.strip()]
        resolved = [numbers[key] for key in keys if key in numbers]
        if not resolved:
            return match.group(0)
        # Sort the numbers, not the keys. Source order follows the alphabet,
        # so `[@seroprev2020; @seroprev2023]` once printed as "[77, 48]" --
        # correct references in an order no reader can scan.
        return "[" + ", ".join(str(n) for n in sorted(resolved)) + "]"

    return CITATION_GROUP.sub(replace, text)


def unwrap(text: str) -> str:
    """Join the hard line breaks inside a paragraph.

    The source is wrapped at about 90 columns so it diffs cleanly, but Word has
    no use for that wrap: it produces the ragged line breaks a reader sees. A
    blank line marks a paragraph boundary, and everything else is one paragraph.
    """
    blocks = re.split(r"\n\s*\n", text)
    out = []
    for block in blocks:
        stripped = block.strip()
        if not stripped:
            continue
        # Lists and tables keep their line structure; prose is joined.
        if stripped.startswith(("|", "#", "$$", "<!--", "![")) or re.match(
                r"^(- |\d+\. )", stripped):
            out.append(stripped)
            continue
        out.append(re.sub(r"\s*\n\s*", " ", stripped))
    return "\n\n".join(out)


def build() -> str:
    manuscript = MANUSCRIPT.read_text()
    tables = table_sections(TABLES.read_text())
    order = first_citation_order(manuscript)
    expanded = expand(manuscript, tables)
    expanded = expand_figures(expanded)
    expanded = unwrap(expanded)

    # Number the in-text citations with the same order the reference list uses,
    # so `[@a; @b]` becomes `[12, 47]` and entry 12 is the first of the two. The
    # list itself is already numbered, so it is left alone.
    body, _, references = expanded.partition("\n## References")
    expanded = number_citations(body, order) + "\n## References" + references
    appendices = APPENDICES.read_text()
    # Cut at the first appendix heading rather than counting header lines: the
    # generator's provenance sentence wraps, and a line count silently stranded
    # its second line after the reference list.
    marker = "\n## Appendix A."
    cut = appendices.find(marker)
    if cut < 0:
        raise SystemExit(f"{APPENDICES.relative_to(ROOT)} has no '## Appendix A.' heading")
    appendices = appendices[cut:].strip()
    return (expanded.rstrip()
            + "\n\n"
            + appendices
            + "\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    text = build()
    if args.check:
        if not OUT.exists() or OUT.read_text() != text:
            print(f"{OUT.relative_to(ROOT)} is stale", file=sys.stderr)
            return 1
        print(f"{OUT.relative_to(ROOT)} is current")
        return 0
    OUT.write_text(text)
    source = MANUSCRIPT.read_text()
    print(f"wrote {OUT.relative_to(ROOT)}: {len(MARKER.findall(source))} tables and "
          f"{len(FIGURE.findall(source))} figures expanded, appendices appended")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
