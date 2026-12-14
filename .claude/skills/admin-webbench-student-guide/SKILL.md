---
name: admin-webbench-student-guide
description: >
  Build and maintain the Reactome WebBench student guide: the newcomer-friendly guide that
  teaches new and student curators to use WebBench (Schema View, Event View, staging and
  committing, batch edit, diagrams, Paper2Path, Gene2Path, Ask the Graph). Finds what
  changed (the live WebBench UserGuide and the curator-list announcements), drafts the
  guide update, fact-checks every claim against the UserGuide, and answers "how does X
  work in WebBench" questions. Run by the editor-in-chief, who owns the guide. Use for
  "update the WebBench student guide", "what changed in WebBench since the last guide",
  "add the latest WebBench deployment to the guide", or a WebBench how-to question.
---

# WebBench student guide

> **Read this first.** This skill is in the repository so the process is shared, but it
> runs as part of **editorial administration by the editor-in-chief**, who owns the
> student guide. The guide document, its Drive location, the mail it is updated from and
> the editor's personal test notes are kept out of this repository **for privacy**; they
> are named in a private configuration (below). Without it, the skill can still answer
> WebBench questions and report what changed in the UserGuide, but it cannot read or
> update the guide.

## Private configuration

Default `~/.config/reactome/webbench-guide/`, overridden by
`REACTOME_WEBBENCH_GUIDE_CONFIG`. Its `local.md` names the guide (a Google Doc), the work
folder (UserGuide snapshots, drafts), the mailing list and search terms for
announcements, the guide's current section layout, and what must never go in the guide.
Read it at the start of every run. Never copy any of it, or any email text, into this
repository.

## Sources, in order of authority

| Source | Use for |
|---|---|
| **WebBench UserGuide** (live, public): `https://raw.githubusercontent.com/reactome/curator-tool-frontend/main/docs/UserGuide.md` | Every claim about screens, buttons, dialogs, limits and shortcuts. Fetch it each run; never answer from a remembered copy. It changes with each deployment. |
| **Curator-list announcements** (mail; replies included) | What shipped, what is pending, and why. Fixes and clarifications are usually in the **replies**, not the first message. |
| **Curator Guide V94** (`../review-internal/Curator_Guide_V94.pdf`; search it, don't read it whole) | Curation practice and the data model, beyond the UI |
| **The live site** (if a browser tool is available) | Screenshots, and settling a conflict between the sources |

Where the UserGuide and an announcement disagree, the newer one usually wins; say which
you used. Where you cannot settle it, flag it in the draft rather than choosing.

**Facts that have changed before, so recheck them every run** (the UserGuide is the
authority, not this list): the home-page launch cards (which apps, and whether Gene2Path's
card is shown); the staged-instance limit (200 at last check: over it, a warning and batch
edit is blocked); batch edit needs explicit row selection; Gene2Path needs no login;
what the duplicate-match dialog offers on commit; unsupported password characters.
In WebBench, "MCP" means the server that queries the Neo4j graph in Ask the Graph.

## Guide conventions

- Open the introduction with the current WebBench home-page screenshot as a figure.
- Show the guide's version number and date; bump both with every update.
- Warm and plain in the introductory sections; precise in reference tables and
  step-by-step procedures.
- New material goes in the guide's updates section, with **shipped** separated from
  **pending / known issues**. Fold a pending item into the main sections once it ships.
- Write for a newcomer who has used the Reactome website but never curated.
- Personal test lists and notes are never put in the guide.

## Updating the guide

The main session is the orchestrator: it drafts the update and owns every edit.

| Step | Who | Output |
|---|---|---|
| 1. UserGuide changes | orchestrator | `python3 userguide_diff.py --snapshots <work folder>/userguide-snapshots` lists sections added, removed and changed since the snapshot used for the last update; `--show "<section>"` gives the diff |
| 2. Announcements | **mail agent** (Agent tool), launched in parallel with step 1 | JSON: each announcement and each reply, with date, what changed, shipped or pending, and the mail link. Brief it to fetch every **message** in full, not thread summaries, from the date of the last guide update |
| 3. Read the guide | orchestrator | the current guide text and its section layout (from `local.md`), noting each statement that steps 1–2 touch |
| 4. Draft | orchestrator | `<work folder>/drafts/guide-update-YYYY-MM-DD.md`: for each change, the guide section, the current text (quoted), the new text, and the source |
| 5. Fact-check | **checker agent**, given only the draft and the live UserGuide (not the orchestrator's reasoning) | per claim: supported, contradicted (with the UserGuide line), or not covered. Fix or flag every contradiction before going on |
| 6. Apply | the editor-in-chief, or the orchestrator if a Google Docs connector with edit rights is present | the updated guide, with a new version number and date; then `userguide_diff.py --save` so the next run compares against this version |

A small update (one announcement, a few UserGuide lines) needs no agents: do steps 2 and
5 in the main session. Say roughly what the agents will cost before launching them for a
large one.

Large Google Docs with many images can come back truncated through Drive tools. Read the
guide's text with the Docs tool rather than exporting the file, and leave image changes
(new screenshots) to the editor in the browser: list them in the draft as
"Screenshot needed: <screen>, <what it should show>".

## Answering WebBench questions

Fetch the live UserGuide and search it (`grep -n`) for the screen or button asked about;
quote the exact labels it uses. For curation practice, search the Curator Guide. If
neither covers it, say so; don't describe a WebBench feature from memory.
