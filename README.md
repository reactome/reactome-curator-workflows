# reactome-curator-workflows

Shared Claude Code workflow skills for Reactome curation and release operations.

## What This Is

[Reactome](https://reactome.org) is a free, open-source, peer-reviewed pathway
database. Human pathways are manually curated at the **reaction** level and
computationally inferred across ~15 other species.

This repository holds the Claude Code **skills** curators use for that work —
markdown instruction files that Claude Code reads directly. Any curator with Claude
Code installed can clone this repo and run any skill. There is no build step and no
dependency beyond Claude Code itself, plus Python 3 for a few skills.

Skills are added incrementally as we vet repeatable workflows. Each skill's full
instructions live in its own `.claude/skills/<name>/SKILL.md`, which is the
authoritative source for how that skill behaves; this file covers what each one is
for and what you need to run it. See `CLAUDE.md` for repo conventions and how to
add a skill.

---

## Setup

### 1. Prerequisites

- macOS Ventura (13) or later, or Linux.
- **Git.** Check with `git --version`. On macOS, if it is missing, run
  `xcode-select --install` and click **Install**.
- **An Anthropic API key from the Reactome organization.** Contact the repo
  maintainer to be added, then create your own key at **console.anthropic.com →
  API Keys → Create Key**. Copy it immediately — it is shown only once.
- **Repository access.** The maintainer must add you as a collaborator; accept the
  emailed invitation before cloning.
- Node.js is **not** needed for any skill.

Install Claude Code:

```bash
curl -fsSL https://claude.ai/install.sh | bash
claude --version
```

### 2. Set your API key

```bash
echo 'export ANTHROPIC_API_KEY="your-key-here"' >> ~/.zshrc
source ~/.zshrc
echo $ANTHROPIC_API_KEY        # should print your key
```

Use the **organizational** key for Reactome work so usage bills to the shared
Reactome credit pool; a personal Claude.ai subscription is separate and
unaffected. When `ANTHROPIC_API_KEY` is set, Claude Code prefers it automatically —
run `/status` inside a session to confirm which credentials are active.

Your key lives only in `~/.zshrc` on your own machine. **Never** commit it, paste it
into a skill or script, or share it in chat or email. If a key is ever exposed,
revoke and rotate it immediately — exposure is the trigger, not misuse.

### 3. Clone the repository

```bash
git clone https://github.com/reactome/reactome-curator-workflows.git \
    ~/Developer/reactome-curator-workflows
cd ~/Developer/reactome-curator-workflows
```

If Git prompts for a password, use a [personal access
token](https://github.com/settings/tokens) with the `repo` scope — not your GitHub
account password.

### 4. Install Python dependencies

Several skills need Python 3 and a few packages. Versions are pinned in
`requirements.txt` so every curator gets the same set:

```bash
pip3 install --user -r requirements.txt
```

If pip reports `externally-managed-environment` (PEP 668), use a virtual environment
instead — see the notes at the top of `requirements.txt`. If pip prints a PATH
warning, add the directory it names to your shell config:

```bash
echo 'export PATH="$HOME/Library/Python/3.x/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

### 5. Run Claude Code

```bash
cd ~/Developer/reactome-curator-workflows
claude
```

**Always launch from inside the repository folder.** Claude Code reads `CLAUDE.md`
and loads all skills from the directory you start it in, and `.claude/settings.json`
in the repo root is what allowlists the external hosts some skills need
(`eutils.ncbi.nlm.nih.gov`, `reactome.org`). Launched elsewhere, those skills fail.

The Claude for Mac desktop app's `</>` Claude Code button runs in an OAuth-only
context and does not read `ANTHROPIC_API_KEY` from your shell — launch from Terminal
for Reactome work.

### 6. Keep up to date

```bash
cd ~/Developer/reactome-curator-workflows
git pull
```

New and updated skills are available immediately — no restart needed if Claude Code
is already running.

---

## Available Skills

Invoke a skill by typing its name at the Claude Code prompt. Claude will prompt you
for anything it needs.

### Review

#### `/review-internal`

Formal structured internal review of a pathway report against Curator Guide V94,
producing a prioritized seven-section review DOCX that opens with a Critical Issues
table collecting every HIGH-priority finding from all seven sections. Literature
references are checked against PubMed via NCBI E-utilities rather than from memory —
author, year and journal per PMID, duplicate references, and citations with no matching
reference. Upload the
pathway report DOCX and
the Curator Guide PDF to the conversation before invoking. Every review applies the
same standards and covers the full report; disease and drug standards apply
automatically where the report carries that annotation.

Pass an optional release version to label the review. The skill asks where to write
the DOCX locally, then tells you to upload it to that release's subfolder of the
[Internal Reviews Drive folder](https://drive.google.com/drive/folders/1J_T0-Ihx8hdsNv75pvrsJqjYwJo3gYpP) — the destination is also written into the
top of the report, so the file carries its own filing instructions.

```
/review-internal "HHV8 Infection" R-HSA-9973849 "Lisa Matthews" 2026-06-16 V95
```

### Pre-curation and curation

#### `/annotate-pathway-from-reviews-or-topic_name`

AI-assisted pre-curation. From supplied references (Mode A: PMIDs, DOIs, or PDFs) or
a biological topic (Mode B), proposes a complete pathway → subpathway → reaction
hierarchy and verifies primary literature via a mandatory ten-step PMID verification
protocol, applying the species/chimeric framework. Produces a first-pass draft for
curator review — it does not touch the database, and ontology/UniProt accessions are
left marked **PENDING CURATOR VERIFICATION**.

```
/annotate-pathway-from-reviews-or-topic_name
```

#### `/extract-reactions`

Extracts a reaction graph for a named pathway from one or more review PDFs. Writes
`<pathway-slug>_reactions.csv` (Title, Input, Output, Catalyst, Regulators, Reviews,
Source1–Source5) plus `<pathway-slug>_references.html`. Each Source cell holds one URL
chosen by a PubMed → PMC → DOI → publisher ladder; PMIDs are resolved live against
NCBI E-utilities and never recovered from training data. Pre-curation draft.

```
/extract-reactions "Wnt Signaling Pathway"
```

#### `/curation-update-from-paper`

Turns a newly published primary paper into a curation update proposal for an
**existing** pathway. Give it the paper (PDF, PMID or DOI) plus the Curator Tool event
export for the pathway it affects. It works out the delta (what the paper ADDS,
REFINES, CONTRADICTS or CONFIRMS for each affected event) and writes one formatted
DOCX. The DOCX carries the logic, the gap analysis, proposed entities and events with
full anatomy and draft summations, ontology terms, verified references, open questions
and a pre-submission checklist. With the `gk-central` server on, it reuses existing
entities rather than duplicating them. Every reference is matched to its PubMed record
before the document renders. Proposes only; never writes to the database.

```
/curation-update-from-paper
```

#### `/curation-gap-fill`

Fills curation gaps from a **review paper**. Give it one paper, usually a review; it
asks you for **anchor nodes**, the existing ST_IDs you think matter. It then proposes
a **new** pathway: existing Reactome content is linked (whole pathways first, single
reactions only where needed), and new reactions are added only where human primary
evidence supports them. Agents read the paper's text and its figures, survey
gk_central, search the human primary literature, compare the proposal with
WikiPathways, KEGG and GO, and check every subpathway's event chain for gaps. Inference
from another species is a last resort, and a review agent re-tests the draft against
the `/review-internal` standards until no HIGH issue remains.

It produces two things, written under `output/<topic>/` (git-ignored):
- **A curator-facing DOCX**, with the decisions you need to make first, then a table of
  contents, the paper's figures, a hierarchy map and tree, a chain diagram for each
  subpathway, reaction tables, the topology checks, and the record of the agents'
  arguments. Every open question lists its options and the exact edit for each.
- **A staging markdown file**, which converts to the JSON that WebBench's **Load
  staged instances from a local file** button accepts. Only new instances are
  staged; existing content is linked, never edited.

```
/curation-gap-fill
```

#### `/curation-charge-states`

Fixes small molecules whose ChEBI ReferenceMolecule is not the pH 7.3 form. It works the
cleanup tracker in reviewed batches: it checks each molecule's reactions in gk_central,
separates simple reference swaps from reactions that need a proton rebalance (checked
against Rhea) and from reactions where protonation is the point (never swapped), and
writes a WebBench file plus a linked checklist for a curator to load and a reviewer to
approve. It can also triage ChEBI IDs that are not in the pH 7.3 mapping, and run a
release-QA check for new off-mapping entities. The tracker and the team's notes are
private and configured locally; the skill stops without them.

```
/curation-charge-states
```

#### `/curation-new-species`

Turns a request to add one or more species to Reactome or Plant Reactome into a WebBench
checklist. It checks the species' NCBI lineage against gk_central so that existing taxa
and cross-references are reused, creates only the intermediate taxa Reactome's own
pattern uses, picks an unused abbreviation, and writes the steps in build order as a
spreadsheet with a status column, ending with a verification query and the handoff.

```
/curation-new-species
```

#### `/curation-build-illustration`

Builds or extends an EHLD-style pathway illustration (1366×768 SVG). The preferred
mode is **modifying an existing published EHLD** fetched by ST_ID (Mode A) — it
describes the base diagram back to you for confirmation, then adds new elements and
writes `<ST_ID>_modified.svg`, never overwriting the published diagram. It can also
build a new EHLD from a written description (Mode B) or an example image (Mode C).

Every biological image part comes from the **Reactome Icon Library** — nothing is
hand-drawn or invented, and anything the library does not cover is surfaced as a gap.
Icons resolve deterministically by accession where you have one (offline, from bundled
tables) and by live name search otherwise. The skill stops for approval of the icon
map before composing. Outputs go to a per-request project directory
(`illustrations/<slug>/`, git-ignored): the SVG, an icon manifest with CC-BY 4.0
attribution, a gaps file, and the downloaded icons.

```
/curation-build-illustration
```

### Analysis

#### `/analysis-reactome-mcp`

Sets up two read-only MCP servers for Claude Code and Claude Desktop: `gk-central`
(a nightly-refreshed copy of gk_central on the curator server) and `ols` (EBI
ontology lookups). It opens with a menu of three functions: **install** both servers
(with an explanation of how they work and a list of what changes on your computer),
**enable or disable** them, and **update** the setup when you choose to (new
password, new server address, new software versions, or checking that the nightly
gk_central refresh has run). Passwords go into the macOS Keychain from your own
terminal — never into the repo, a Claude config file, or the chat — and gk_central
connection details come from a connection card (curators email Marc Gillespie for
it), not this public repo. Once a server is on, `/review-internal`,
`/release-doi-batch`, `/curation-update-from-paper`, `/curation-gap-fill`,
`/curation-charge-states`, `/curation-new-species`, `/analysis-go-term-review` and
`/admin-curation-tracking` use it for database and ontology checks.

```
/analysis-reactome-mcp            # opens the menu
/analysis-reactome-mcp install
/analysis-reactome-mcp disable gk-central
/analysis-reactome-mcp update
```

#### `/analysis-go-term-review`

Twice-monthly review of how GO changes affect Reactome, run by the editor-in-chief: GO
terms being obsoleted, merged, renamed or discussed on the GO mailing lists and tickets,
checked against what Reactome curation uses in gk_central, plus a full sweep of GO's edit
file for used terms that are already obsolete or are obsoletion candidates. It reads the
editor-in-chief's GO mail, so the mail settings and past reports are private and
configured locally; without them it runs the sweep alone and says the mail was not
checked.

```
/analysis-go-term-review
```

### Release

#### `/release-doi-batch`

Generates a CrossRef DOI batch XML file (schema 5.3.1) for a release from DOIs.xlsx.

```
/release-doi-batch V97
```

#### `/release-qa-tracker`

Turns QA comparison output into a multi-sheet curator tracker workbook with per-row
Status dropdowns (`Not Done` / `Fixed` / `Skipped`) and a Comments column. Runs
`compare_dirs.sh` against two QA output directories, or starts from an existing Google
Sheets URL / `.xlsx` / `.csv`. Pauses for curator approval of the included-vs-skipped
file list before building the workbook.

```
/release-qa-tracker
```

### Editorial administration

These run as part of editorial administration by the editor-in-chief. They are shared so
the process is documented; the documents they work from stay private (see
[Private Configuration](#private-configuration)).

#### `/admin-curation-tracking`

Editorial administration, run by the editor-in-chief. Rebuilds the primary curation
tracker and the monthly curation report from the Team_Projects sheet, gk_central, the
release calendar, meeting minutes and the planning document. The skill is shared so the
process is documented, but it needs access to private planning documents, and their links
and team details are kept in a private configuration on the editor-in-chief's machine,
not in this repo, for privacy. Without that configuration it lists the files it needs and
stops.

```
/admin-curation-tracking
```

#### `/admin-webbench-student-guide`

Builds and maintains the WebBench student guide, which teaches new curators to use
WebBench. It finds what changed (the live WebBench UserGuide and the curator-list
announcements), drafts the guide update, and fact-checks every claim against the
UserGuide before the editor-in-chief applies it. It also answers WebBench how-to
questions from the live UserGuide. The guide document and the mail are private and
configured locally.

```
/admin-webbench-student-guide
```

#### `/admin-drive-readme`

Regenerates the Reactome Team Drive README as a formatted Google Doc from the live
folder inventory. Supports `--dry-run` (preview, no write) and `--depth N` (inventory
depth, default 2).

```
/admin-drive-readme --dry-run
```

### Outreach

#### `/spotlight-article-drafter`

Drafts a candidate Reactome "Research Spotlight" article from a paper that used
Reactome data or tools, producing both forms at once: the short one-paragraph homepage
teaser and the expanded long-form version, with an editorial note. Once a curator
approves the wording, `build_spotlight_doc.py` (stdlib only) renders the final
`SpotlightSummaries-<Surname><Year>.docx`: corresponding authors with emails and ORCID
iDs, citation, web link, short and long summary, with real hyperlinks. The Joomla HTML
is a separate step, after the publish date is set.

```
/spotlight-article-drafter
```

---

## Prerequisites by Skill

| Skill | Requirements |
|---|---|
| `/review-internal` | Pathway report DOCX and Curator Guide PDF uploaded to the conversation; Python 3 (stdlib only) and access to `eutils.ncbi.nlm.nih.gov` for PMID verification |
| `/annotate-pathway-from-reviews-or-topic_name` | claude.ai Pro/Team/Enterprise (Projects) or the Claude API; PubMed and PMC MCP servers recommended; internet access for Mode B |
| `/extract-reactions` | One or more review-article PDFs; internet access to `eutils.ncbi.nlm.nih.gov` |
| `/curation-update-from-paper` | The paper (PDF, PMID or DOI) and the pathway's Curator Tool event export or ST_ID; Python 3 with `python-docx` (and `matplotlib` for diagrams); access to `eutils.ncbi.nlm.nih.gov`; `gk-central` and `ols` servers recommended |
| `/curation-gap-fill` | The paper (PDF preferred, so its figures can be read) and your anchor-node ST_IDs; Python 3 with `python-docx` and `matplotlib`; macOS (figure rendering uses the built-in PDFKit via `swift`); the `gk-central` and `ols` servers (see `/analysis-reactome-mcp`); network access to `eutils.ncbi.nlm.nih.gov`, `reactome.org`, `www.wikipathways.org`, `rest.kegg.jp`, `api.geneontology.org` and `www.guidetopharmacology.org`; the `curation-update-from-paper` folder alongside it (shared helpers) |
| `/curation-charge-states` | The private configuration (`REACTOME_CHARGE_STATES_CONFIG`) and edit access to the cleanup tracker via the Google Sheets connector; the `gk-central` and `ols` servers; Python 3 (`openpyxl` for the link script); network access to `www.rhea-db.org` and `ftp.expasy.org`; the `curation-gap-fill` folder alongside it |
| `/curation-new-species` | The species request (email or pasted); the `gk-central` server; access to `eutils.ncbi.nlm.nih.gov`; Python 3 with `openpyxl` |
| `/curation-build-illustration` | Python 3 (stdlib only); network access to `reactome.org` for name search and icon/EHLD download (accession lookup works offline); a base-EHLD ST_ID for Mode A, or a sample image for Mode C |
| `/analysis-reactome-mcp` | Python 3 (stdlib only); `uv`; Claude Code and/or Claude Desktop; the gk_central connection card — email Marc Gillespie for it (for `gk-central`) |
| `/analysis-go-term-review` | The `gk-central` server; for the mail part, the private configuration (`REACTOME_GO_REVIEW_CONFIG`) and a Gmail connector; Python 3 (stdlib only); network access to `raw.githubusercontent.com`; `WebFetch` for GitHub tickets |
| `/release-doi-batch` | DOIs.xlsx from the Team Drive; Python 3 with `pandas` and `openpyxl` |
| `/release-qa-tracker` | Python 3 with `openpyxl`; two QA output directories, or an existing comparison file |
| `/admin-curation-tracking` | Editor-in-chief only: the private configuration (`REACTOME_TRACKING_CONFIG`); Google Drive, Docs and Sheets connectors with read access to the planning sources and edit access to the tracker folder; the `gk-central` server; Python 3 (stdlib only) |
| `/admin-webbench-student-guide` | For guide updates: the private configuration (`REACTOME_WEBBENCH_GUIDE_CONFIG`), a Gmail connector and a Google Docs connector; Python 3 (stdlib only); network access to `raw.githubusercontent.com` |
| `/admin-drive-readme` | Python 3; Google API client libraries (in `requirements.txt`); OAuth credentials at `~/.config/reactome/credentials.json` |
| `/spotlight-article-drafter` | The candidate paper (PDF, DOI, or URL) |

> **Host allowlisting.** In Claude Code launched from the repo root,
> `.claude/settings.json` allows `WebFetch` to `eutils.ncbi.nlm.nih.gov` and
> `reactome.org`, so `/extract-reactions` resolves PMIDs without a prompt.
> `/curation-build-illustration` and `/curation-gap-fill` fetch through their bundled
> Python helpers instead, so they ask for Bash approval on first run — that is
> expected, not a misconfiguration. (`/curation-gap-fill` reaches NCBI, reactome.org,
> WikiPathways, KEGG, the Gene Ontology API and Guide to Pharmacology; KEGG is used
> as a comparison only and nothing from it is copied into a proposal.) The same goes
> for `/curation-charge-states` (Rhea: `www.rhea-db.org`, `ftp.expasy.org`),
> `/analysis-go-term-review` and `/admin-webbench-student-guide`
> (`raw.githubusercontent.com`). In claude.ai (browser), add both hosts manually via
> **Settings → Capabilities → Domain allowlist**. Without network access, PMID
> resolution and icon search fail rather than falling back to fabricated values.

---

## Private Configuration

Some skills work from material that cannot go in a public repo: planning documents,
trackers, mail and contacts. They keep the process here and read the private part from
a folder on your machine, named by an environment variable:

| Skill | Variable | Without it |
|---|---|---|
| `/admin-curation-tracking` | `REACTOME_TRACKING_CONFIG` | stops and lists the files it needs |
| `/admin-webbench-student-guide` | `REACTOME_WEBBENCH_GUIDE_CONFIG` | answers WebBench questions only |
| `/analysis-go-term-review` | `REACTOME_GO_REVIEW_CONFIG` | runs the GO edit-file sweep only |
| `/curation-charge-states` | `REACTOME_CHARGE_STATES_CONFIG` | stops (needs the cleanup tracker) |
| `/curation-new-species` | `REACTOME_NEW_SPECIES_CONFIG` | asks who gets the handoff |

Each defaults to a folder under `~/.config/reactome/`. To use a private Google Drive
folder instead (so it syncs between your Macs), set the variable in
`~/.claude/settings.json`:

```json
{ "env": { "REACTOME_GO_REVIEW_CONFIG": "/Users/<you>/My Drive/Reactome/GO Reports/config" } }
```

Never commit anything from these folders. Keep credentials out of them: OAuth tokens
stay in `~/.config/reactome/`, passwords in the macOS Keychain.

---

## Using Skills Outside Claude Code

To use a skill in the claude.ai desktop app, zip its directory and upload it via
**Customize → Skills → Upload ZIP**:

```bash
zip -r review-internal.zip .claude/skills/review-internal/
```

Some skills use files from a sibling skill, so zip the folders together:

- `/curation-gap-fill`: with `curation-update-from-paper` (helpers, reference documents)
- `/curation-charge-states`: with `curation-gap-fill` (`staging_from_md.py`)
- `/admin-webbench-student-guide`: with `review-internal` (Curator Guide V94)

---

## Quick Reference

| What you want to do | Command |
|---|---|
| Go to the repo | `cd ~/Developer/reactome-curator-workflows` |
| Start Claude Code | `claude` |
| Check active credentials | `/status` (inside Claude Code) |
| Check session token usage | `/cost` (inside Claude Code) |
| Update the repo | `git pull` |
| Exit Claude Code | `/exit` or `Control-C` |

---

## Troubleshooting

**`claude: command not found`** — Claude Code is not on your PATH. Close and reopen
Terminal. If it persists, re-run the install command.

**`Error: Invalid API key`** — Run `echo $ANTHROPIC_API_KEY`. If blank, redo Setup
step 2. Check for stray spaces or quotation marks inside the key in `~/.zshrc`.

**Claude Code uses my Claude.ai account instead of the API key** — `ANTHROPIC_API_KEY`
is not exported. Check with `echo $ANTHROPIC_API_KEY`, and run `/status` inside Claude
Code to see the active method.

**Python import errors when running a skill** — Re-run
`pip3 install --user -r requirements.txt` from the repo root. If pip reports
`externally-managed-environment`, use the virtual-environment route in Setup step 4.

**GitHub prompts for a password during clone** — Use a personal access token with the
`repo` scope, not your account password.

**PMID resolution returns blanks, or icon search fails** — You launched Claude Code
from outside the repository folder, so the host allowlist in `.claude/settings.json`
never loaded. Restart from `~/Developer/reactome-curator-workflows`.

---

## Repository Structure

```
reactome-curator-workflows/
├── CLAUDE.md                      ← repo conventions + "Adding a New Skill" SOP
├── README.md                      ← this file
├── requirements.txt               ← pinned Python dependencies for all skills
├── .gitignore
├── illustrations/                 ← generated illustration outputs (git-ignored)
├── output/                        ← generated skill outputs, e.g. proposals (git-ignored)
└── .claude/
    ├── settings.json              ← host allowlist + read-only MCP tool permissions
    └── skills/
        ├── review-internal/                             ← + Curator Guide V94, Data Model
        │                                                  Glossary V95, naming-rule files
        ├── annotate-pathway-from-reviews-or-topic_name/  ← + RLE annotation reference
        ├── extract-reactions/
        ├── curation-update-from-paper/                  ← + RLE reference, Guide extract,
        │                                                  build_update_doc.py (shared helpers)
        ├── curation-gap-fill/                           ← + build_pathway_proposal.py,
        │                                                  staging_from_md.py, graphics and
        │                                                  comparison helpers
        ├── curation-charge-states/                      ← + queries.cypher, write_batch.py,
        │                                                  tier_c_exceptions.tsv
        ├── curation-new-species/                        ← + build_checklist.py
        ├── curation-build-illustration/                 ← + EHLD/Icon Library specs,
        │                                                  icon_mappings/, reactome_icons.py
        ├── analysis-reactome-mcp/                       ← + reactome_mcp.py
        ├── analysis-go-term-review/                     ← + queries.cypher, go_edit_sweep.py
        ├── release-doi-batch/                           ← + generate_crossref_xml.py
        ├── release-qa-tracker/                          ← + compare_dirs.sh
        ├── admin-curation-tracking/                     ← + team_projects_report.py
        ├── admin-webbench-student-guide/                ← + userguide_diff.py
        ├── admin-drive-readme/                          ← + update_drive_readme.py
        └── spotlight-article-drafter/
```

Each skill directory holds its own `SKILL.md` plus the scripts, templates, and
reference documents it needs. Open a skill's directory to see its bundled materials.

---

## Contributing

Skills are added by pull request — see **Adding a New Skill** in `CLAUDE.md` for the
checklist. Suggestions and bug reports are welcome as GitHub issues. When proposing a
change to a curation standard or reference file, cite the specific section of the
Curator Guide or Data Model Glossary that supports it, and note the guide version.

---

## Contact

- Repo maintainer: Marc Gillespie (SJU) — open a GitHub
  [issue](https://github.com/reactome/reactome-curator-workflows/issues) for repo or
  skill questions
- Curation standards questions: consult Curator Guide V94
