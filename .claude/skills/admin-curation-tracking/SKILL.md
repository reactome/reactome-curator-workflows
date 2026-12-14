---
name: admin-curation-tracking
description: >
  Editorial administration: rebuild the Reactome curation primary tracker and the monthly
  curation report, using the Team_Projects sheet as the primary source and checking
  gk_central. Run by the editor-in-chief; it needs access to private planning documents
  that are not in this repository. Use for "rebuild the goals tracker", "monthly curation
  report", "what changed since last month", "add <project> to the tracker", "<pathway>
  moved to V100", or recording a curator's self-reported status.
---

# Curation tracking (editorial administration)

> **Read this first.** This skill is in the repository so the process is documented and
> shared, but it runs as part of **editorial administration by the editor-in-chief**.
> It works from planning documents, meeting minutes and curator status reports that are
> not public, so **those documents, their links, and everything specific to the team are
> kept out of this repository for privacy.** They live in a private configuration on the
> editor-in-chief's machine (see [Private configuration](#private-configuration)).
> Without that configuration and access to the files below, the skill stops and says
> what is missing. It never guesses a document or a status.

## Files and access it needs

| # | Source | Used for | Access |
|---|---|---|---|
| 1 | **Team_Projects** Google Sheet, *Projects* tab | Primary source for every pathway's status and target release | Read |
| 2 | **gk_central** (the `gk-central` MCP server from `/analysis-reactome-mcp`) | Whether each next-release project is flagged `doRelease`; matching sheet IDs to the database | Read |
| 3 | **Release Calendar** Google Sheet, *Release calendar* tab | Actual release and final-slice dates (the `actual release` column) | Read |
| 4 | **Curator Team Meeting Minutes** Google Doc | Events, decisions, schedule changes | Read |
| 5 | **Weekly teleconference minutes** Google Doc | Events, decisions, schedule changes | Read |
| 6 | **Annual curation planning document** (e.g. the 2027 plan) | The tracker's forward plans: SAB areas and owners, partners, aims, each curator's plans by release | Read |
| 7 | **Primary tracker** Google Doc (`Reactome_Curation_Tracker_<years>`) and its Drive folder, with an `Archive` subfolder | The document this skill updates in place | Read + edit |
| 8 | **Monthly report** Google Docs (`YYYY-MM_Reactome_Monthly`) in the same folder | One per month, all curators in one doc | Create + edit |
| 9 | **Curator self-reports** (usually email) | A curator's own list outranks the sheet for that curator's rows | Supplied by the editor-in-chief |

Connectors: Google Drive, Docs and Sheets, signed in as an account that can read 1–6 and
edit 7–8. Connectors belong to the account that set them up, so a Claude Code CLI session
needs its own Google access. Without edit access, draft the changes and apply them in the
app or by hand.

## Private configuration

Everything team-specific lives outside the repo, by default in
`~/.config/reactome/curation-tracking/` (override with `REACTOME_TRACKING_CONFIG`):

| File | Holds |
|---|---|
| `local.md` | Links and IDs for sources 1–8, the Drive folder, the working directory, the curator list, and standing facts and decisions that must carry from run to run |
| `team.json` | Maps the names used in Team_Projects to the short names used in the reports (read by `team_projects_report.py`) |

**At the start of every run, read `local.md`.** If it is missing, stop: tell the user this
skill needs the editor-in-chief's private configuration and list the files above. Do not
search Drive for substitutes.

Never copy anything from `local.md`, the sources or the outputs into this repository,
including in examples, commit messages or issues. Outputs go to the Drive folder and the
working directory named in `local.md`.

## Process

**Outputs, two kinds only:**
- The primary tracker, updated in place so its link holds. Copy it to `Archive` first if
  the update is structural.
- One monthly report per month, with all curators in that one doc.

**Source order** (higher wins where they conflict):
1. Team_Projects, Projects tab: pathway status and target release.
2. gk_central: `doRelease` flags and matching sheet IDs. Its `releaseDate` and `Release`
   nodes hold *planned* dates; never report them as actual dates.
3. Release Calendar: actual release and final-slice dates.
4. Meeting minutes: events, decisions, schedule changes.

A curator's self-report outranks the sheet for that curator's own rows. Save it in the
working directory as `overlays/YYYY-MM_curator_reports.md`, use it in the primary, and
list the differences from the sheet under *Data corrections*. Do not edit Team_Projects.

**What Team_Projects does not cover.** It tracks pathway status only, and only current
state. So it is primary for pathway rows, not for the whole tracker. Never drop work
because it has no sheet row:
- Carry every non-pathway item (editorial, grants, AI, platform, team-wide) forward from
  the last tracker, marked as last reported.
- Keep sheet-less pathways with the note "No sheet row".
- Keep the team-wide and editor lanes in the Gantt, and the editor-in-chief in every
  monthly report.
- Keep the strategic context, curator goals by release, and revision history sections.
- Past months cannot be reconstructed from the sheet: write them from dated events and
  label outcomes as current. Past periods read as outcomes, future periods as plans.

**Forward plans.** Each run, read the planning document (6) and the latest curator meeting
minutes, and update the primary's plans section for the coming year.

**Sources table.** The primary ends with a Sources table (Document, linked | Used for |
Last accessed). Update the date for every document read, and add a row for any new
source. Rows without a link (gk_central, emailed reports) say how they were obtained.

## Run sequence

1. Read `local.md`, then read the sources with the connectors.
2. Save the Projects tab as JSON (the Sheets `get_values` result) or CSV. Query gk_central
   for each sheet ID's `doRelease` and `releaseDate`, save as a JSON list of
   `{"id", "dr", "rd"}`, and run the check:

       python3 team_projects_report.py projects.json --last-shipped 98 --next 99 --gk gk.json

   It prints counts by curator and release, the projects per release, and the checks that
   need a person: next-release projects not flagged for release, projects flagged before
   external review, and sheet IDs missing from gk_central. It writes nothing but stdout.
3. **Review gate.** Bring every conflict between sources to the editor-in-chief before
   writing. Never invent a status; if no source says, leave the cell for the curator.
4. Update the primary in place, and create or update the month's report.
5. Check the counts against the sheet, read each doc back, and compare the new primary
   with the previous version curator by curator. Report anything removed.

Cadence: first week of each month. Deliberately not automated: an unattended run fails
silently once a Google sign-in lapses.

## The primary's layout

Three graphical tables: **Monthly goals** (one row per month), **Legend** (one color per
curator, from `team.json`), and a **Gantt chart** (lanes by curator and target release,
bars for the release cycle, release months highlighted). Team_Projects has no start dates,
so bars show the release cycle only. Call it the "primary", never the "master".

Status vocabulary: `scoped` · `active` · `internal review` · `external review` ·
`released` · `blocked` · `postponed` · `submitted` · `complete` · `rejected`.

## `team.json` format

```json
{
  "names": {"Full Name As In Sheet": "Short"},
  "colors": {"Short": "F08080", "Team-Wide": "B0C4DE"}
}
```

Names not in `names` are reported under *Others*. Without `team.json` the report uses the
sheet's names as they are.
