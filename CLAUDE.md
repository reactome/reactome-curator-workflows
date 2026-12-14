# Reactome Curator Workflows

## What This Repository Is

Shared Claude Code workflow skills for Reactome curation and release operations.
Skills are markdown instruction files Claude Code reads directly — any curator with
Claude Code can clone this repo and run any skill. No build process, no dependencies
beyond Claude Code itself (plus Python 3 for a few skills).

Skills are added incrementally as we vet repeatable workflows. This repo is
curator-driven; if you develop a workflow worth sharing, open a PR.

> **How to read this file.** CLAUDE.md is the orientation index — what the repo is,
> how it's laid out, and a short pointer to each skill. Full instructions for a skill
> live in its own `SKILL.md` (and companion files), which Claude Code loads when the
> skill runs. Don't duplicate skill internals here; link to them.

---

## Repository Structure

```
reactome-curator-workflows/
├── CLAUDE.md                      ← you are here (orientation index)
├── README.md                      ← setup instructions for new users
├── requirements.txt               ← pinned Python deps for all skills
└── .claude/
    ├── settings.json              ← Claude Code host/network allowlist
    └── skills/
        ├── review-internal/                              ← /review-internal
        ├── annotate-pathway-from-reviews-or-topic_name/  ← /annotate-pathway-from-reviews-or-topic_name
        ├── extract-reactions/                            ← /extract-reactions
        ├── curation-update-from-paper/                   ← /curation-update-from-paper
        ├── curation-gap-fill/                            ← /curation-gap-fill
        ├── curation-charge-states/                       ← /curation-charge-states
        ├── curation-new-species/                         ← /curation-new-species
        ├── curation-build-illustration/                  ← /curation-build-illustration
        ├── analysis-reactome-mcp/                        ← /analysis-reactome-mcp
        ├── analysis-go-term-review/                      ← /analysis-go-term-review
        ├── release-doi-batch/                            ← /release-doi-batch
        ├── release-qa-tracker/                           ← /release-qa-tracker
        ├── admin-curation-tracking/                      ← /admin-curation-tracking
        ├── admin-webbench-student-guide/                 ← /admin-webbench-student-guide
        ├── admin-drive-readme/                           ← /admin-drive-readme
        └── spotlight-article-drafter/                    ← /spotlight-article-drafter
```

Each skill directory holds its own `SKILL.md` plus any scripts, templates, and
reference documents it needs (PDFs, lookup tables, helpers). Open a skill's
directory to see its bundled materials.

---

## The Reactome Curation Context

Reactome is a free, open-source, peer-reviewed pathway database. Human pathways are
manually curated and computationally inferred across ~15 other species; researchers
use it for pathway analysis, drug-target identification, and systems biology.
Institutional homes: OICR (Toronto), EMBL-EBI (Hinxton), St. John's University
(New York), UC Berkeley (Berkeley). NYU Grossman (New York) is a past affiliation.

Key public resources:
- Website / GitHub: https://reactome.org · https://github.com/reactome
- Pathway Browser: https://reactome.org/PathwayBrowser/
- ContentService (REST API): https://reactome.org/ContentService/
- OLS4 (ontology term lookup): https://www.ebi.ac.uk/ols4/

---

## Curation Model

Reactome curates human biology at the **reaction** level. Each reaction encodes its
input/output PhysicalEntities (proteins, complexes, small molecules, DNA/RNA),
catalyst activity (GO molecular function + catalytic entity), regulation, literature
references (PubMed IDs), and species (human by default; inferred for others).
Reactions group into Pathways and higher-level Pathways. Every curated entity has a
stable DB_ID and a human-readable ST_ID (e.g. `R-HSA-XXXXXXX`).

Authoritative standards (copies bundled in `review-internal/`):
- **Curator Guide V94** — naming, complex/set representation, evidence codes,
  cross-reference standards (UniProt, ChEBI, NCBI Gene, Ensembl, GO), disease
  pathway structure, orthology inference. → `Curator_Guide_V94.pdf`
- **Data Model Glossary V95** — data model terms, entity types, relationship
  semantics. → `Claude_ReactomeDataModelGlossary_V95_Final.docx.pdf`

---

## Release Cycle

Reactome releases ~3–4 times per year: curation of new/updated pathways → internal
peer review (`/review-internal`) → DOI assignment via CrossRef batch XML,
schema 5.3.1 (`/release-doi-batch`) → species inference → export and QC → public
release. **DOIs.xlsx** (in the Team Drive, not this repo) tracks DOIs per release
with curator/reviewer assignments; `/release-doi-batch` reads it from a local path.

---

## Available Skills

One-line orientation per skill; see each skill's `SKILL.md` for full instructions,
inputs, and options.

### Review

- **`/review-internal`** — Formal structured review of a pathway report
  against Curator Guide V94; outputs a prioritized seven-section review DOCX that
  opens with a Critical Issues table of every HIGH-priority finding. Section 3 runs
  `verify_pmids.py`, resolving every PubMed URL in the report against NCBI
  E-utilities; PMIDs are never validated from training data.
  Requires the report DOCX + Curator Guide PDF in the conversation. No pathway-type
  modifiers — disease and drug standards apply automatically where the report
  carries that annotation. Takes an optional release version (e.g. `V95`) that
  labels the review and names the shared-Drive subfolder the curator uploads to;
  the skill writes locally and does not upload. When the `gk-central` and `ols`
  MCP servers are on, it also runs verified read-only checks against the live
  gk_central copy and OLS (`gk_central_checks.md`): entity-chain breaks, GO terms
  in use and obsolete terms, literature per event, credits, name and coordinate
  problems, disease/drug annotation. It runs without them.

### Pre-curation and curation

- **`/annotate-pathway-from-reviews-or-topic_name`** — AI-assisted pre-curation
  (v1.5). From a topic (Mode B) or supplied references/PMIDs/DOIs/PDFs (Mode A),
  proposes a full pathway → subpathway → reaction hierarchy and verifies primary
  literature via a mandatory ten-step PMID protocol, applying the species/chimeric
  framework. Does **not** touch the database or resolve ontology/UniProt IDs (those
  are flagged PENDING CURATOR VERIFICATION). Needs claude.ai Projects or the API;
  PubMed + PMC MCP servers recommended.

- **`/extract-reactions`** — Extracts a reaction graph for a named pathway from
  review PDFs; writes a reactions CSV (inputs/outputs/catalysts/regulators + a
  PubMed>PMC>DOI>publisher source ladder) and an HTML reference list. PMID
  resolution via NCBI E-utilities (`eutils.ncbi.nlm.nih.gov`); never from training
  data. Pre-curation draft.

- **`/curation-update-from-paper`** — Turns a newly published primary paper into a
  curation update proposal for an **existing** pathway. Takes the paper (PDF/PMID/DOI)
  plus the curator's exported event report, works out the delta, and writes one
  formatted DOCX: logic, gap analysis (ADDS/REFINES/CONTRADICTS/CONFIRMS per affected
  event), proposed entities and events with full anatomy and draft summations,
  ontology terms, verified references, open questions, pre-submission checklist.
  Queries `gk-central` (via `/analysis-reactome-mcp`) so proposals reuse existing
  entities and follow the pathway's own species convention rather than the generic
  rule; degrades gracefully when the server is off. PMIDs resolved via NCBI
  E-utilities, never from training data, then checked mechanically by
  `verify_references.py`: every citation is matched against its PubMed record on
  first author, initials, year, journal and title, and a mismatch **refuses the
  render** — the guard against a reconstructed DOI resolving to a confidently wrong
  paper. Reuses the Curator Guide and RLE reference bundled in sibling skills.
  Renders through `build_update_doc.py` (needs `python-docx`; `matplotlib` for the
  diagrams, optional). Sections 3–5 are landscape; each proposed event carries a
  drawn reaction diagram from `reaction_graphic.py` (inputs/outputs/catalyst/
  regulators, preceding and following events, reused entities tagged with their
  ST_ID and new ones dashed and tagged NEW), and the open questions render as a
  colour-coded priority checklist under an optional decision flowchart. ST_IDs are
  probed against reactome.org and only released ones are linked, since an
  in-progress branch is not public and would otherwise 404. Proposes only — never
  writes to the database.
  To build a new pathway from a review paper instead, use `/curation-gap-fill`.

- **`/curation-gap-fill`**: fills curation gaps from a review paper. It starts from
  one paper, usually a review, and asks the curator for anchor nodes (existing
  ST_IDs). Agents extract candidate events from the text and the figures, survey
  gk_central, find human primary evidence, and compare the proposal with
  WikiPathways, KEGG (comparison only, never copied) and GO (`compare_resources.py`).
  The orchestrator assembles a new hierarchy. It reuses existing content as whole
  pathways first, single reactions only where a parent pathway is mostly unrelated,
  and entities always. It checks every subpathway's event chain for breaks, and infers
  from another species only as a last resort: a non-human reaction plus a human one
  citing it in `inferredFrom`. Each new event and pathway gets an explicit
  event-class assessment and a disease status (judged on the biology, not on drug
  participation), and cell type where the evidence places it. A review agent tests
  the draft against the `/review-internal` standards until no HIGH issue remains.
  Outputs:
  - a curator-facing DOCX (`build_pathway_proposal.py`): decisions first, a table of
    contents, the source figures, a hierarchy map and tree, chain diagrams per
    subpathway (`pathway_graphics.py`), reaction tables, checks, and the agents'
    arguments; each open question lists its options and the exact edit for each
  - a staging markdown that `staging_from_md.py` converts to the JSON WebBench's
    "Load staged instances from a local file" accepts. It stages new instances only,
    checking every slot against the bundled `reactome_domain_model.json`.

  `gtopdb_lookup.py` resolves Guide to Pharmacology ligand IDs from GtoPdb's keyless
  bulk files. The skill shares its reference documents and DOCX, diagram and PubMed
  helpers with `/curation-update-from-paper`. It proposes only and never writes to
  the database.

- **`/curation-charge-states`** — Fixes small molecules whose ChEBI ReferenceMolecule is
  not the pH 7.3 form (the pH 7.3 / charge-state cleanup). Mode 1 works a batch from the
  cleanup tracker: gk_central queries place each molecule in each reaction, and reactions
  are classed as reference swap (A), proton rebalance against Rhea (B), or do-not-swap
  (C, `tier_c_exceptions.tsv`). Parallel molecule-analyst agents and an independent batch
  checker feed an orchestrator that alone writes the tracker and the files.
  `write_batch.py` writes new ReferenceMolecules as a WebBench staging JSON (through
  `curation-gap-fill/staging_from_md.py`) and the edits to existing instances as a linked
  checklist. Mode 2 triages ChEBI IDs missing from the mapping; mode 3 is a release-QA
  check. The tracker, source lists and team notes are private, in a local configuration
  (`REACTOME_CHARGE_STATES_CONFIG`), never in the repo. Proposes only.

- **`/curation-new-species`** — Turns a request to add species (often for Plant Reactome
  projections) into a WebBench checklist holding only the steps gk_central shows are still
  needed. Fetches the NCBI lineage, finds the lowest taxon already in gk_central, follows
  Reactome's own pattern for which intermediate taxa to create (it skips NCBI's unnamed
  clades), picks templates and an unused abbreviation, and writes the checklist as an
  .xlsx with a status dropdown (`build_checklist.py`, `openpyxl`). WebBench labels follow
  the live UserGuide. Handoff contacts are private (`REACTOME_NEW_SPECIES_CONFIG`,
  optional). Proposes only.

- **`/curation-build-illustration`** — Builds/extends an EHLD-style pathway
  illustration (1366×768 SVG). **Preferred mode: modify an existing published EHLD
  fetched by ST_ID (Mode A)** — describes the base back for confirmation, then adds
  new elements, preserves the original, and writes `<ST_ID>_modified.svg`. Can also
  build a new EHLD from scratch from a description (Mode B) or example image (Mode C).
  All art comes from the Reactome Icon Library — never hand-drawn or invented; icons
  resolved deterministically by accession (bundled `icon_mappings/` + the helper's
  `map`) first, live name `search` otherwise. Follows the bundled official Reactome
  specs (`EHLD_Specs_and_Guidelines.pdf`, `Icon_Library_Guidelines.pdf`). Needs
  Python 3 and network access to `reactome.org` (name search, icon + EHLD download;
  `map` is offline). The helper also provides `place` (id-namespaced icon
  embedding) and `validate` (spec check — run on every output). Ships an optional
  **Figma plugin** (`figma-plugin/`) as an alternative to Illustrator for the
  hand-tuning step; not for Mode A. See the skill's `SKILL.md`.

### Analysis

- **`/analysis-reactome-mcp`** — Two read-only MCP servers for Claude Code and
  Desktop: `gk-central` (nightly copy of gk_central on the curator server) and `ols` (EBI OLS).
  Opens with a menu of three functions: install (explains how the servers work and
  what changes locally), enable/disable, and curator-initiated update. Runs through
  the stdlib helper `reactome_mcp.py`. Passwords live in the macOS Keychain, entered
  by the curator in their own terminal — never in the repo, a Claude config file,
  or the chat; gk_central host/ports are private too (the repo is public). Other
  skills use these servers optionally.

- **`/analysis-go-term-review`** — Twice-monthly review of GO changes that affect
  Reactome, run by the editor-in-chief. A mail agent reads the GO mailing-list notices,
  ticket digests and assigned tickets while the orchestrator sweeps GO's edit file
  (`go-edit.obo` on master) through gk_central for used terms that are obsolete (query
  2a) or obsoletion candidates (2b); `go_edit_sweep.py` gives replacements and their
  gk_central status. Writes a short report of actions, assigned tickets, open discussion
  and carried-forward items. The mail label, account and past reports are private
  (`REACTOME_GO_REVIEW_CONFIG`); without them it runs the sweep only. Read-only.

### Release

- **`/release-doi-batch`** — Two stages: `format_release_sheet.py` converts a
  release's curation tracking sheet (e.g. `Release 97.xlsx`) into the canonical
  DOIs.xlsx worksheet layout used by prior releases, validating StableIDs, DOIs,
  curator/contributor ORCIDs and per-project consistency; `generate_crossref_xml.py`
  then produces the CrossRef DOI batch XML. Requires DOIs.xlsx locally and
  Python 3 + pandas + openpyxl.

- **`/release-qa-tracker`** — Turns QA comparison output (via `compare_dirs.sh`, or
  an existing Sheets/xlsx/csv) into a multi-sheet curator tracker workbook with
  per-row Status dropdowns and Comments, after a curator-approval review gate.
  Needs Python 3 + `openpyxl`.

### Editorial administration

Run by the editor-in-chief. The workflow is shared; the documents it works from are not
(see [Private Configuration](#private-configuration)).

- **`/admin-curation-tracking`** — Editorial administration, run by the editor-in-chief.
  Rebuilds the primary curation tracker and the monthly curation report from the
  Team_Projects sheet (primary), gk_central `doRelease` checks, the release calendar,
  meeting minutes and the planning document, with a review gate before anything is
  written. Shared here for the process only: every document link, curator detail and
  standing decision lives in a private configuration on the editor-in-chief's machine
  (`REACTOME_TRACKING_CONFIG`) and must never be committed. The skill lists
  the files it needs and stops without that configuration. Bundles
  `team_projects_report.py` (stdlib only).

- **`/admin-webbench-student-guide`** — Builds and maintains the WebBench student guide
  for new curators, run by the editor-in-chief. `userguide_diff.py` compares the live,
  public WebBench UserGuide (curator-tool-frontend `docs/UserGuide.md`) with the snapshot
  used for the last update; a mail agent collects curator-list announcements and their
  replies; the orchestrator drafts the update and an independent checker agent verifies
  every claim against the UserGuide. Also answers WebBench how-to questions from the live
  UserGuide. The guide, its Drive location and the mail are private
  (`REACTOME_WEBBENCH_GUIDE_CONFIG`).

- **`/admin-drive-readme`** — Regenerates the Team Drive README as a formatted
  Google Doc from the live folder inventory. Python 3 + Google API client libraries;
  OAuth credentials at `~/.config/reactome/`. Supports `--dry-run`, `--depth N`.

### Outreach

- **`/spotlight-article-drafter`** — Drafts a candidate Reactome "Research Spotlight"
  article from a paper that used Reactome data or tools, producing both forms at once:
  the short one-paragraph homepage/archive teaser and the expanded long-form version.
  After approval, `build_spotlight_doc.py` renders the final
  `SpotlightSummaries-<Surname><Year>.docx` (corresponding authors with emails and
  ORCIDs, citation, web link, both summaries). The Joomla HTML is a separate step.

---

## Private Configuration

This repo is public. Several skills work from material that is not: planning documents,
trackers, mail, contacts. Those skills keep the **process** here and read everything
private from a folder on the curator's machine, named by an environment variable. Each
folder holds a `local.md` the skill reads at the start of every run.

| Skill | Variable | Without it |
|---|---|---|
| `/admin-curation-tracking` | `REACTOME_TRACKING_CONFIG` | stops and lists the files it needs |
| `/admin-webbench-student-guide` | `REACTOME_WEBBENCH_GUIDE_CONFIG` | answers WebBench questions and diffs the UserGuide; no guide updates |
| `/analysis-go-term-review` | `REACTOME_GO_REVIEW_CONFIG` | runs the GO edit-file sweep only |
| `/curation-charge-states` | `REACTOME_CHARGE_STATES_CONFIG` | stops (needs the cleanup tracker) |
| `/curation-new-species` | `REACTOME_NEW_SPECIES_CONFIG` | asks who gets the handoff |

Each variable defaults to a folder under `~/.config/reactome/` (named in the skill's
`SKILL.md`). To keep the folder somewhere else, such as a private Google Drive folder that
syncs across machines, set the variable in the `env` block of `~/.claude/settings.json`.
Never commit anything from these folders, and never copy their contents into a skill,
an example, a commit message or an issue. Credentials do not belong in them either:
OAuth tokens stay in `~/.config/reactome/`, passwords in the macOS Keychain.

---

## Chrome Extensions

**`AICurator`** — a browser extension covering a similar pre-curation path to
`/extract-reactions`, driven from a Google Sheet rather than Claude Code. Not part
of this repo; install from the Chrome Web Store:
<https://chromewebstore.google.com/detail/aicurator/jkdcmghlpgfilhdlngmopljpocpbnhdc>

Ralf Stephan maintains AICurator and handles its support — take questions, bug
reports, and feature requests for the extension there rather than to this repo's
issue tracker.

Open it on a fresh Google Sheet. Four tabs:

1. **Main** — pick or create a project (a folder under `<Downloads>/aicurator/`)
   bound to a Google Sheet, configure the AI provider, manage settings.
2. **Extract** — feed review-article PDFs and a pathway name to an LLM, resolve
   PMIDs against PubMed, write a 12-column reaction table to the sheet.
3. **Summate** — for each row, send the cited PMID-prefixed PDFs and the row
   context to an LLM, draft a Reactome-style summation paragraph, write it to
   column B.
4. **Canonize** — replace protein/gene mentions in columns A-F with their
   canonical UniProt-confirmed (human-only, reviewed-first) gene symbols.

> A `pmid-tagger` extension previously lived in this repo at
> `chrome-extensions/pmid-tagger/`; it was removed in `3578fb3` (2026-05-06) in
> favour of AICurator. Recover it with
> `git checkout 3578fb3^ -- chrome-extensions/pmid-tagger/` if needed.

---

## Claude Code Configuration

`.claude/settings.json` holds the host allowlist Claude Code reads on launch from the
repo root. It allows `WebFetch` to `eutils.ncbi.nlm.nih.gov` and `reactome.org`,
and pre-approves the read-only MCP tools of the `gk-central` and `ols` servers
(tool names only — no credentials; the write tool is not listed).

Note which mechanism each skill actually uses. `/extract-reactions` resolves PMIDs via
`WebFetch`, so the eutils entry is what skips its permission prompt.
`/curation-build-illustration` reaches `reactome.org` through its bundled
`reactome_icons.py` (python urllib, run under Bash), so it is governed by Bash
approval rather than this rule — the `reactome.org` entry covers `WebFetch` access to
the same host. `/curation-gap-fill` is the same: its helpers (PubMed checks, the
WikiPathways/KEGG/GO comparison, the Guide to Pharmacology bulk files) run under Bash,
so curators approve them on first use. So do `/curation-charge-states` (Rhea at
`www.rhea-db.org` and `ftp.expasy.org`), `/analysis-go-term-review` (`go_edit_sweep.py`
reads GO's edit file from `raw.githubusercontent.com`; queries 2a and 2b have the
gk_central server load the same file itself) and `/admin-webbench-student-guide`
(`userguide_diff.py` reads the WebBench UserGuide from `raw.githubusercontent.com`). A
new skill that fetches via Bash needs a Bash permission, not a `WebFetch(domain:…)` line.

> **claude.ai (browser) users:** the allowlist file does not apply — add those hosts
> manually via **Settings → Capabilities → Domain allowlist**, or PMID resolution and
> icon search/download will fail (values are never fabricated from training data).

---

## Team

Marc Gillespie (SJU, repo maintainer) · Lisa Matthews (SJU) · Joel Weiser
(OICR) · Guanming Wu (OHSU) · Adam Wright (OICR) · Ian Holmes (UC Berkeley) ·
Ralf Stephan (AICurator maintainer).

Curation-standards questions: consult Curator Guide V94.
Repo/skill questions: open a GitHub issue.

---

## Adding a New Skill

1. Create a directory under `.claude/skills/` named for your skill.
2. Add `SKILL.md` with YAML frontmatter (`name`, `description`) and step-by-step
   instructions.
3. Add any supporting files the skill references (scripts, templates, reference docs).
4. Add any new Python dependencies to the root `requirements.txt`, pinned — don't
   have your `SKILL.md` tell curators to `pip install` things itself.
5. If the skill authenticates to an external service, request least privilege.
   For Google APIs that means naming the narrowest scopes that cover the calls you
   actually make, not reaching for `auth/drive` (read + write + delete on every
   file in every Drive the curator can reach). See the `SCOPES` comment in
   `admin-drive-readme/update_drive_readme.py` for a worked example, including why
   a token cached under broader scopes has to force re-consent.
6. Keep anything private out of the skill: document IDs and links, people's names and
   contacts, mail, internal decisions. Put them in a private configuration folder named
   by an environment variable (see [Private Configuration](#private-configuration)),
   and have the skill say what it needs and stop, or do less, without it.
7. Open a PR describing what the skill does and when to use it.

Keep skills focused on a single repeatable workflow, and keep their full
documentation in the skill directory — this file only needs a one-line pointer.
See existing `SKILL.md` files for the expected format and level of detail.

---

## What This Repo Is Not

- Not a replacement for the Curator Guide (canonical version in the Team Drive).
- Not a place for raw data files (DOIs.xlsx, release databases, pathway reports).
- Not a code repository — production scripts belong in the appropriate `reactome/*`
  repos. Scripts here are workflow helpers used directly by curators via Claude Code.
