# AGENTS.md — schema for this project

West Nile virus in Europe: a three-paper research programme (data panel →
transferable forecasting → delay-aware short-term forecasting).

This file is the **schema layer** of the project's memory, following the
LLM-wiki pattern (https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f).
It tells any agent how the wiki is structured and how to maintain it.

## Three layers

| Layer | Where | Who owns it |
|---|---|---|
| **Raw sources** | `data/` (immutable), and external sources named in `notes/21-ecdc-access.md` and `notes/22-environment-sources.md` | nobody edits; new retrievals are new dated files |
| **The wiki** | `notes/` — interlinked markdown pages | the **agent** writes and maintains all of it |
| **The schema** | this file | co-evolved with the user |

The programme's plans are *deliverables*, not the wiki:
`MASTER-PLAN.md`, `papers/*/PLAN.md`, `papers/paper-1-data-panel/SCOPE.md`.
The wiki **links to them and synthesises** — it never restates them.
On any conflict, the plan file wins; the wiki is then corrected.

## Wiki conventions

- Files are numbered by kind: `00-index`, `05-standing-decisions`, `10-active`,
  `20–23` entities (data), `30` papers, `40–41` concepts/methods, `50` sources,
  `60-log`.
- `notes/00-index.md` is the catalogue: every page listed with a one-line
  summary, grouped by category. Update it on every ingest.
- `notes/60-log.md` is chronological and append-only. Entry format:
  `## [YYYY-MM-DD] type | title` (types: `ingest`, `discovery`, `decision`,
  `housekeeping`, `lint`). Keep it greppable: `grep "^## \[" notes/60-log.md | tail -5`.
- Cross-link pages with relative links. A page that mentions an entity should
  link to its page.
- **Replace, never append.** When new information supersedes stored text, edit
  that block in place. Never stack "update:" paragraphs or keep parallel copies.
- **One fact, one home.** State a fact once, in its natural page, and link to it.
- Claims carry a date and, where relevant, a source. Measurements (e.g. Napoli
  4 → 72) live in the page that needs them, not in five places.

## Operations

**Ingest.** When a new source arrives (paper, dataset, email decision): read it,
discuss if useful, write or update a page, update `00-index.md`, update every
affected entity/concept page, append a `log.md` entry. One source often touches
several pages.

**Query.** Search the wiki first —
`~/agent-memory/qmd-mem.sh search "<terms>" -c west-nile` (add `-c` always to
prevent cross-project leakage). Synthesise with citations to pages. **File good
answers back as wiki pages** — comparisons, analyses and connections should not
stay in chat history.

**Lint.** On request: find contradictions between pages, stale claims that a
later source superseded, orphan pages, concepts mentioned but lacking a page,
missing cross-references, and gaps worth a web search. Log the pass.

## Memory (qmd)

- The wiki is indexed as the qmd collection **`west-nile`** (root `notes/`).
- After editing: `~/agent-memory/qmd-mem.sh save notes/<file>.md` (validate +
  re-index + embed; seconds, local, free).
- The `memory_query` tool's `collection` filter is unreliable for this project —
  prefer the scoped CLI search above.
- Durable decisions belong in `notes/05-standing-decisions.md`; current state in
  `notes/10-active.md`.

## Code and data rules

- `make test` must pass before committing; `make extract` regenerates the
  interim vintage table.
- `data/raw/` is immutable and versioned; `data/interim/` and `data/processed/`
  are regenerable and not versioned.
- Synthetic material lives only in `papers/paper-2-transferability/sandbox/`
  and is never quoted as a finding.
