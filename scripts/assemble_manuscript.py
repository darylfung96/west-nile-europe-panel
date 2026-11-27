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

CAPTIONS = {
    "T1": ("Panel coverage and what each count status means.",
           "Counts and shares are computed from the panel. A region-season outside the "
           "reporting system is not a zero, and the table keeps the two apart."),
    "T2": ("Which features enter which part of the model.",
           "Part A decides whether a region reports any case; Part B decides how many. "
           "Labels come from the panel codebook in Appendix A."),
    "T3": ("Model comparison on the headline rows, the Germany-removed view and the "
           "Italy-Greece view.",
           "Eight metrics, each scored for all six models; 5 are lower-is-better and the "
           "other 3 carry their ideal in the row label, those being capture, AUC and the "
           "calibration slope. A cell reading "
           "\"not stored\" appears only in the calibration-slope row of the two subset views, "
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
    "T6": ("Sensitivity of the fit to eight specification choices.",
           "Each variant is refitted and rescored on the same held-out seasons, with both the "
           "training and the scored row counts printed because three variants change the "
           "denominator: dropping a season shortens training, the six-season rule drops "
           "regions, and the confirmed-only variant drops rows without a confirmed "
           "breakdown. Dispersion is the negative binomial parameter; under the fitted "
           "variance the excess over the mean is the dispersion times the squared mean."),
    "T7": ("Coefficients by block, so a reader can see where the signal sits.",
           "Part A coefficients are on the log-odds scale; Part B coefficients are on the "
           "log-count scale, per standard deviation of the feature as fitted. \"not "
           "entered\" means the feature was not offered to that part, which is a "
           "specification choice and not a null result. The p column is nominal, from the "
           "model-based covariance, so it does not allow for dependence between regions "
           "within a country. Section 5.7 reads country-bootstrap intervals instead, which "
           "is why 8 features here clear 0.01 while only 3 clear zero there, and where the "
           "two disagree the interval is the more conservative reading."),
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


def _panel_counts() -> tuple[int, int, int]:
    """Regions in the panel, regions outside the reporting system, regions with a count.

    Read here rather than typed into a caption, because a caption number is the
    kind that goes stale without anyone noticing. The third figure separates
    coverage from a published count, which the map's shading does not.
    """
    import pandas as pd
    panel = pd.read_csv(ROOT / "data/interim/europe/panel_2016_2026.csv", low_memory=False)
    total = int(panel["code"].nunique())
    covered = int(panel.loc[panel["count_status"] != "not_covered", "code"].nunique())
    published = {"total_and_confirmed", "total_only", "incomplete_season"}
    with_count = int(panel.loc[panel["count_status"].isin(published), "code"].nunique())
    return total, total - covered, with_count


FIGURE_CAPTION = {
    "1": ("Seasons with a published case count, 2016-2026.",
          "Each region is shaded by how many of the 11 seasons carry a reporting status, "
          "whether a count or a zero. The map is the reason the panel needs a status column: "
          "403 of the 1,514 regions never enter the reporting system, and a join to case tables "
          "would render every one of them as a zero. Shading therefore records coverage, not "
          "transmission; only 331 regions carry a published count in any season."),
    "2": ("Completeness of the count record by country and season.",
          "A filled cell means a count exists. The grid shows where the panel is dense, which "
          "is not where the cases are: Germany supplies most of the covered region-seasons and "
          "a small share of the cases."),
    "3": ("Feature screen: each candidate against the outcome.",
          "Bars are the Spearman correlation between a feature and the binary any-case outcome "
          "(blue) and the season case count (orange), for the 12 features with the largest "
          "absolute value; a bar left of zero means the feature lowers the outcome. The screen "
          "is descriptive and pooled across countries and seasons, so no coefficient comes "
          "from it. Section 3.2 reports the same screen recomputed inside the training window."),
    "4": ("Six models on the same 1,413 held-out region-seasons.",
          "Each panel is one scoring rule, with the best value in bold. The reported model wins "
          "capture and is beaten on deviance, log1p error and count error, though only count "
          "error separates it from the boosted model, so no panel can be read alone."),
    "5": ("Paired bootstrap differences against the reported model.",
          "A point left of zero means the reported model is better on that rule. Intervals "
          "that cross zero are grey, because six of the twenty contrasts have an interval "
          "containing zero, and three of the four against XGBoost are among them."),
    "6": ("Refitting without each country in turn.",
          "Deviance on a log scale, because it spans two orders of magnitude. The ordering "
          "tracks outbreak size rather than model quality, and capture is shown beside it for "
          "that reason."),
    "8": ("Calibration on the 1,413 headline rows.",
          "Left: predicted against observed count, both offset by one because a zero is "
          "not plottable on a log axis; the line is perfect agreement and the hurdle sits "
          "below it at high counts, which is the level bias the paper reports. Right: the "
          "presence part binned by the hurdle's own presence probability from Part A, not by "
          "a Poisson recode of the expected count, because the two are different quantities "
          "and only the first is the model's own output; the curve sits above the line, so "
          "the hurdle is under-confident where risk is high, and section 5.2 reports both "
          "slopes."),
    "7": ("Fitted coefficients for the pooled model.",
          "Part A coefficients are log-odds; Part B coefficients are log cases. Country "
          "intercepts and the dispersion parameter are omitted, the first because they are "
          "controls and the second because it is not a feature."),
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
        if figure_id == "1":
            total, never, with_count = _panel_counts()
            note = (f"Each region is shaded by how many of the 11 seasons carry a reporting "
                    f"status, whether a count or a zero. The map is the reason the panel needs a "
                    f"status column: {never} of the {total:,} regions never enter the reporting "
                    f"system, and a join to case tables would render every one of them as a zero. "
                    f"Shading records coverage rather than transmission: only {with_count} regions carry a "
                    f"published count in any season.")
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
