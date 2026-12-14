---
name: curation-charge-states
description: >
  Fix Reactome small molecules whose ChEBI ReferenceMolecule is not the pH 7.3 form (the
  "pH 7.3 cleanup", charge states, major microspecies). Three modes: (1) work a batch of
  molecules from the cleanup tracker: check gk_central, classify each reaction as a
  reference swap, a proton rebalance or a do-not-swap case, and write the WebBench files
  for a curator to load and a reviewer to approve; (2) triage ChEBI IDs that are not in
  the pH 7.3 mapping; (3) a release-QA check for new off-mapping SimpleEntities. Uses
  parallel agents for multi-molecule batches and triage. Use for "next pH 7.3 batch",
  "work the pilot molecules", "triage the unmapped ChEBI IDs", "charge-state QA for V100".
  Proposes only; never writes to gk_central.
---

# Charge-state cleanup (pH 7.3 forms)

Reactome follows Rhea and UniProt: a small molecule is represented by its major
microspecies at pH 7.3 (not 7.4, for consistency with Rhea and MetaCyc). Some
SimpleEntities point at a ReferenceMolecule for another form: an acid instead of its
anion, NH3 instead of NH4+, and so on. This skill fixes them in reviewed batches and
keeps new ones from coming in.

**Never treat the mapping as find-and-replace.** Where the molecule sits in a reaction
decides what a swap does:

| Tier | Where the molecule sits (query 2) | What the fix needs |
|---|---|---|
| **A** reference swap | On both input and output (inside complexes and sets too), or catalyst only | Repoint the ReferenceMolecule; check the displayed name |
| **B** rebalance | Input only or output only: consumed or produced | Swap, then rebalance H+ against the matching Rhea reaction |
| **C** do not swap | On `tier_c_exceptions.tsv`, or a salt-dissolving reaction ("X HCl dissolves") | A case note for an expert; no automatic change |

Molecule tier: C if any of its reactions is C; A/B if both A and B occur; otherwise A or B.
When a curator rules a new case to be tier C, add it to `tier_c_exceptions.tsv`.

## Private configuration

The tracker, the source lists, the team's notes, email threads and the batch files are
not in this repository. They live in a private folder, by default
`~/.config/reactome/charge-states/` (override with `REACTOME_CHARGE_STATES_CONFIG`).
Its `local.md` names:
- the live tracker (Google Sheet) and the source sheets it was built from
- where batch files and agent output go (the **work folder**)
- who reviews batches and who to ask about WebBench
- open conflicts and decisions still pending

**Read `local.md` at the start of every run.** If it is missing, stop: say this skill
needs the private configuration and access to the tracker, and do not search Drive for
substitutes. Never copy anything from it, the tracker or the batch files into this
repository.

## What it needs

- The `gk-central` and `ols` MCP servers (`/analysis-reactome-mcp`).
- The Google Sheets connector, with edit access to the tracker. Without it, work from the
  tracker's CSV export and give the person the row updates to paste.
- Network access under Bash to `www.rhea-db.org` and `ftp.expasy.org` (Rhea), approved on
  first use.
- Python 3; `openpyxl` only for `add_webbench_links.py`. `write_batch.py` uses
  `../curation-gap-fill/staging_from_md.py`, so that folder must be alongside this one.

## Tracker layout (what the skill reads and writes)

| Tab | One row per | Columns the skill fills |
|---|---|---|
| Molecule worklist | wrong-form ChEBI ID | Tier, Target RM action, Old RM action, Balance check, Status, JSON batch ID, Notes |
| SimpleEntity worklist | SimpleEntity | Status, JSON batch ID, Duplicate SE after swap? |
| Affected reactions | reaction × SimpleEntity | Role, Reaction tier, Rhea ID, Balance after swap, Notes |
| Diagrams | diagram | nothing (people mark validator results) |
| JSON batch log | batch | a new row per batch |
| Unmapped pool | unmapped ChEBI ID | Triage, Proposed pH 7.3 ChEBI, Notes (mode 2) |

**Status values:** Not started · In analysis · Proposed · JSON generated · Loaded in
WebBench · In review · Changes requested · Approved · Applied in gk_central · Verified ·
Deferred · Won't fix. The skill sets statuses up to **JSON generated**, and **Verified**
after the post-commit check. People set every other status, the Reviewer and the Review
decision.

**IDs in the tracker** are `=HYPERLINK(url, dbId)` formulas with the number as the label,
so lookups still match. Events link to
`https://curator.reactome.org/curatortool/event_view/instance/<dbId>`, everything else to
`.../schema_view/instance/<dbId>`. Use curator.reactome.org, never newcurator. Where a
cell lists several pathways, put the normal (non-disease) pathway first and link to it
(query 4). Write new rows the same way, and link instances the same way in messages.

## Agents

Use the Agent tool, and launch independent agents in one message so they run in
parallel. Each writes `<work folder>/agents/<batch>/<name>.json` plus a digest of half a
page or less. **The main session is the orchestrator:** it alone writes the tracker and
the batch files, and it re-runs a query rather than taking an agent's claim on trust.

| Agent | When | Job | Must not |
|---|---|---|---|
| **molecule analyst**, one per molecule | Mode 1, batch of 2+ molecules, or any molecule with 20+ reactions | Run queries 1, 2 and 5 for its molecule; classify every reaction with the evidence (roles found); for tier B find the Rhea reaction and the H+ change; propose Target RM action, Old RM action and duplicates; list every difference from the tracker | write the tracker or batch files; rule a new tier C case (flag it instead) |
| **batch checker**, one per batch | Mode 1, always, before files are written | Given the assembled batch spec and the rules below, re-run queries 1 and 2 itself and test every rule; return pass/fail per item | edit anything; see the analysts' reasoning (give it the spec and rules only, so its read is independent) |
| **triage agent**, one per ~25 IDs | Mode 2 | For each ChEBI ID: charge and "is conjugate acid/base of" relations in ChEBI (via `ols`), Rhea usage, and whether a pH 7.3 form exists; propose *already pH 7.3 form*, *candidate CHEBI:x*, or *no form in ChEBI* with the evidence | write the tracker; propose a form it did not find in ChEBI |

A one-molecule batch with fewer than 20 reactions needs no analyst: the orchestrator
does the analysis itself. The checker still runs. Agents cost tokens, so for a pilot-size
batch, say roughly what the agents will cost before launching them.

## Mode 1: work a batch

1. **Pick rows.** On *Molecule worklist*, take Status = Not started, Pilot = Yes first.
   One molecule per batch for polymers and generic classes (heparan sulfate, dextran
   sulfate, "RCOOH", N-glycan precursors); otherwise 5 or fewer. Re-read each row from the
   live sheet, then set Status = In analysis and Assigned to.
2. **Analyse** (analysts, or the orchestrator for a small batch). Refresh the facts from
   gk_central and update the tracker where they differ, saying what changed. Classify
   each reaction. For tier B, find the Rhea reaction for the swapped form:

       https://www.rhea-db.org/rhea?query=chebi:<number>&columns=rhea-id,equation,chebi-id&format=tsv&limit=100

   Record the Rhea ID and the H+ change. With no Rhea match, set Balance check = No Rhea
   reaction and leave the reaction for a curator.
3. **Decide the actions.**
   - Target RM: reuse the existing target RM if query 1 finds one; otherwise create it.
   - **Conflict:** if the target is disputed in `local.md`, or ChEBI has no pH 7.3 form,
     set Target RM action = Verify mapping conflict and stop for that molecule.
   - Old RM: obsolete it, with the target as replacement, **only if** every SimpleEntity
     using it is in this batch (query 1 nSE = SEs in scope). Otherwise keep it and
     repoint only the listed SEs.
   - Duplicates: query 5. A hit means Duplicate SE after swap? = Yes; the curator merges.
   - Set Status = Proposed.
4. **Check.** Assemble the batch spec (format in `write_batch.py`) and run the batch
   checker. Fix every failure, or drop the item from the batch with a note.
5. **Write the files** into `<work folder>/batches/<BATCH-ID>/`:

       python3 write_batch.py spec.json --out-dir "<work folder>/batches/<BATCH-ID>"

   This writes `<BATCH-ID>.json` (new ReferenceMolecules, for WebBench "Load staged
   instances from a local file") and `<BATCH-ID>_edits.md` (the repoints, H+ changes and
   obsoletions, as a linked checklist). Edits to existing instances stay a checklist
   until the WebBench `updatedInstances` format is confirmed, because that format needs
   each instance's full current state and a stale copy would overwrite colleagues' edits.
6. **Log.** Add a row to *JSON batch log*, put the batch ID on every molecule and SE row
   it covers, and set Status = JSON generated.
7. **Hand off.** Give the person both file paths and what to check, with a WebBench link
   for every changed instance. They load the file, work the checklist, run the diagram
   validator (marking *Diagrams*), and send the batch to the reviewer.
8. **Verify after commit.** gk-central is a nightly copy, so check the day after the
   person says the batch was committed: re-run queries 1 and 2, confirm no listed SE
   still points at the old RM and the obsoleted RMs are gone, then set Status = Verified.

## Mode 2: triage unmapped ChEBI IDs

These are ChEBI IDs in Reactome that are not in Rhea's pH 7.3 mapping at all, so nobody
knows yet whether they are right. Take Triage = Not triaged rows from *Unmapped pool*, in
chunks of about 25, and run triage agents in parallel. The orchestrator checks a sample
of each agent's calls itself, then writes Triage = Proposed with the evidence in Notes.
A curator confirms each call. Confirmed pairs extend the rulebook, so the release check
covers them.

## Mode 3: release-QA check

1. Download Rhea's mapping:
   `https://ftp.expasy.org/databases/rhea/tsv/chebi_pH7_3_mapping.tsv`
2. Run query 3 with every pair whose two IDs differ.
3. Drop SimpleEntities already on the tracker and molecules on `tier_c_exceptions.tsv`.
   Report the rest as new off-mapping SimpleEntities, with WebBench links, for the
   release QA tracker.

When Rhea publishes a new mapping, diff it against the targets already on the tracker
and flag every row whose target changed before any further batch uses it.

## Rules

- gk_central is read-only from here. Every change goes through WebBench and a reviewer.
- Never set Approved, Reviewer or Review decision. Never change a tier C row except to
  add notes.
- Re-read a tracker row before writing it; someone may have edited it. Where an offline
  copy and the live sheet disagree, the live sheet wins.
- These swaps should not change displayed names in diagrams. Drugs protonated at pH 7.3
  (quinine, ciprofloxacin and similar) may still need name or narrative edits: flag them.
- Obsoleting ReferenceMolecules produces large add/delete counts at release. Note each
  batch's obsoletions so they can go in the release notes and to GO.
