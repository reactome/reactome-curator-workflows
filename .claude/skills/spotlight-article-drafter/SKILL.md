---
name: spotlight-article-drafter
description: Draft candidate Reactome "Research Spotlight" articles — both the short (one-paragraph) and expanded/long-form versions — that highlight a published paper's use of Reactome data or tools. Use this whenever Lisa asks to draft, write, or generate a Spotlight article, a "candidate spotlight," a spotlight blurb/summary, or asks whether a paper would make a good Spotlight — even if she just attaches a PDF/DOI and says something like "spotlight this," "is this a good candidate," "write up the long and short versions," or points at a paper found in a journal-scan/candidate deck and asks for the write-up. Also use it when she references the Spotlight tracking spreadsheet, the Spotlight archive, or a "how was Reactome used" slide and wants article text produced from it. Once a curator approves the wording, it also renders the final SpotlightSummaries-<Surname><Year>.docx (corresponding authors with emails and ORCIDs, citation, web link, short and long summary) — use it for "this is approved, make the final". It does NOT do the HTML/Joomla formatting, which is a separate step taken after a curator has approved the wording and a publish date.
---

# Reactome Spotlight Article Drafter

## What this produces

Reactome's homepage features one paper per month in a "Research Spotlight" that
highlights an interesting or high-profile use of Reactome data/tools in the
literature. Each Spotlight has two forms, both drafted at once:

- **Short summary** — a single, dense paragraph (roughly 120-170 words) for the
  homepage teaser and the permanent Spotlight Archive list.
- **Long summary** — three or four paragraphs (roughly 300-400 words) giving
  background, method detail, and broader significance, reached from the "More"
  button on the homepage.

The work happens in two stages:

1. **Draft** (Steps 1-6): both versions plus an editorial note, for a curator to
   review and edit.
2. **Final** (Step 7), only after a curator approves the wording: the approved
   text rendered as `SpotlightSummaries-<FirstAuthorSurname><Year>.docx` in the
   month's folder, in the layout the curators use (corresponding authors, citation,
   web link, short summary, long summary).

Both stages are for a curator (Lisa or a colleague) to review and schedule —
never publish them or contact authors on her behalf.

## Before you start: gather the inputs

You need, at minimum, the candidate paper itself (PDF, DOI, or URL). It's very
common for this to arrive alongside a slide deck or notes that already
identify *how the paper used Reactome* — curators often screen candidates in
batches and record a "How was Reactome used?" summary plus a Pros/Cons
assessment per paper before drafting. Use these notes as a head start, not as
ground truth: treat every factual claim in them (which PMID, which model
system, which figure, which pathway) as a hypothesis to confirm against the
actual paper in Step 1, not a fact to carry forward. Screening is done in
batches from memory or quick skims, so small errors creep in — a transposed
digit in a PMID, a paper misremembered as an animal study when it's actually
cultured cells, that kind of thing — and they're easy to miss if you draft
straight from the notes. If something in the paper doesn't match the notes,
say so plainly in the editorial note (Step 6) and draft from what the paper
actually says.

If the paper is a large PDF, read it in pages (methods and results sections
matter most here — introductions/abstracts alone are rarely enough to write
an honest expanded version).

**When the paper is paywalled or full text won't load:** don't fill the gaps
with inference. Draft from whatever you can confirm — the abstract, any
accessible figures, an open-access preprint version — and treat everything
else (a specific pathway name, a supplementary figure, a citation) as
unconfirmed. Say explicitly, in the editorial note, which claims are
confirmed from primary text and which are reported secondhand (from the
curator's notes, from a search-result snippet, from a summary a research
subagent produced) and haven't been independently verified. A curator can
decide whether to chase down full access; they can't un-trust a draft that
quietly presented an inference as a fact.

## Step 1 — Pin down exactly how Reactome was used

This is the most important step, because it determines what you can honestly
claim in the article. Search the paper (Methods, Results, figure legends, and
supplementary methods) for every mention of "Reactome" and answer:

- **Which Reactome tool/resource?** e.g. pathway overrepresentation analysis,
  GSEA/ReactomeGSA, the Functional Interaction (FI) network/FIViz Cytoscape
  plugin, the Pathway Browser, downloaded Reactome gene sets (.gmt), Reactome
  as one of several interaction/pathway databases feeding a custom network,
  ReactomePA, iPANDA, or something else.
- **What did it contribute to the paper's conclusions?** Was it central to a
  key finding, or a supporting/validation step, or just one of several
  resources used in passing?
- **Are specific named pathways or Stable IDs cited?** If the paper names
  pathways (e.g. "Interferon signaling", "Collagen degradation") you can link
  them; if it only used Reactome as a generic data source (e.g. inside a PPI
  network alongside STRING/BioGRID/IntAct) there may be nothing specific to
  link, and you should not invent a pathway link that isn't in the paper.
  Never guess or fabricate a Stable ID (`R-HSA-...`) or numeric `DB_ID`. This
  applies just as much to an ID that arrives secondhand — from a curator's
  notes, or from a research subagent's summary — as to one you'd make up
  yourself: "plausible-looking" isn't "verified." Only put a pathway link in
  the article once you (or the source you're quoting directly) have actually
  seen that ID attached to that pathway name, e.g. in the paper's own text or
  on reactome.org. If you're not sure, name the pathway in plain text without
  a link rather than guess at the ID.
- **Is Reactome named in a figure or table?** This matters for the curator's
  decision (see Step 5) even though it doesn't change the article text.

Be honest about how central or peripheral the usage was. Reactome's own
archive includes plenty of Spotlights where Reactome was one of several tools
(see `references/examples.md`) — the goal is an accurate description, not an
inflated one. Overstating Reactome's role is the single easiest way to make a
curator distrust the draft.

## Step 2 — Collect the bibliographic facts

Full paper title, first author (+ "et al." if more than ~3 authors, matching
archive convention), journal, and the month/year to cite (the archive
consistently cites the *issue* month, e.g. "August 2026," not the exact online
publication date — check both and prefer the issue/print date if the two
differ). Get the DOI or a stable article URL for linking the title.

Resolve the PMID through NCBI E-utilities (search the DOI with the `[doi]` tag),
never from memory, and check that the PubMed record's title, authors, journal
and issue date match the paper. PubMed's `pubdate` is also the quickest way to
find the issue month when the PDF shows only a year.

Collect the **corresponding authors**, which the final document opens with:

- **Names and emails** come from the paper's correspondence line. Use only the
  authors the paper marks as corresponding.
- **ORCID iDs** come from the article's Crossref record
  (`https://api.crossref.org/works/<DOI>`, the `ORCID` field on each author).
  Confirm each iD on `https://pub.orcid.org/v3.0/<iD>/person` (the name must
  match). If neither source has one, say so; never guess an iD.
- If an email you want is not in the paper (for example a senior author who is
  not the corresponding author), it can be found on that author's other PubMed
  records, but say where it came from and that this paper doesn't confirm it.

## Step 3 — Calibrate style against the archive

Read `references/examples.md` before drafting. It holds verbatim short/long
pairs from the Spotlight archive together with the house conventions they
demonstrate — the opening formula, how explicitly Reactome's role must be named,
pathway naming and linking, where the PMID goes, length bounds, the curator
footnote device, and the two-form protocol in force since October 2025. Where a
convention there conflicts with a general instinct about summary writing, follow
the convention. It is a sample of the archive, not all of it, so treat a pattern
absent from it as unsettled rather than forbidden. If you have live access to the
tracking spreadsheet
(https://docs.google.com/spreadsheets/d/1F0v7altKbHRCbdDDkJprpYJbol36fbN7DE7W_uS9Qj4)
pull a few recent rows too, since new examples accumulate monthly and reflect
the curators' current preferences. Notice, across examples:

- Short versions open with "In their [Month Year] [Journal] article/paper,
  '[Title],' [Author] et al. ..." and stay to one paragraph.
- Long versions often (not always) open with a background paragraph that sets
  up the problem *before* naming the paper, then introduce the paper and its
  approach, then get specific about the Reactome methodology and findings,
  then close with significance/implications.
- Sentences are dense but plain — no marketing language, no unsupported
  superlatives. Claims are attributed to the study ("the authors show...",
  "Gallop et al. find...").
- Reactome's specific contribution is always named precisely (the tool, the
  pathways, the finding it supported) rather than referenced vaguely as
  "bioinformatics analysis."

## Step 4 — Draft the short version

One paragraph, ~120-170 words. Structure:

1. "In their [Month Year] [Journal] article, “[Title](url)”, [Author] et al.
   ..." — what the paper did/found, in plain terms.
2. How Reactome was specifically used and what it revealed (from Step 1).
3. One closing sentence on the takeaway or broader implication.

Format the title as a markdown link to the DOI, `“[Title](https://doi.org/…)”`,
and link named Reactome pathways as
`[pathway text](https://release.reactome.org/PathwayBrowser/#/R-HSA-…)`. Check
each ID against the pathway name on reactome.org (or the gk-central server)
before linking. This keeps the text ready for the final document (Step 7), which
turns these into real hyperlinks.
Prefix the draft with a `[Spotlight publish date]` placeholder rather than
guessing a date; a curator assigns that when scheduling.

## Step 5 — Draft the expanded version

300-400 words in three or four paragraphs, written to stand alone (don't assume
the reader saw the short version). Keep to that length: the approved finals are
about twice the length of the short summary, not longer. Typical shape:

1. **Background** — the problem or open question the field faced, without
   naming the paper yet (1-2 paragraphs for a general audience).
2. **This paper's approach** — introduce the paper by name/date/journal and
   describe the experimental design at a level a non-specialist reader can
   follow.
3. **The Reactome-specific method and result** — go into real detail here:
   what was fed into Reactome, what algorithm/analysis was run, what it
   returned, and how that supported the paper's conclusions. This is the
   section curators scrutinize most, since it's the actual evidence for
   whether the paper deserves a Spotlight.
4. **Significance** — close with why the finding matters / what it enables,
   generally 1-2 sentences, matching the paper's own stated implications
   rather than adding claims of your own.

Same linking conventions as the short version. Where the long summary first
names the paper ("Zhang et al. (2026), in the July 23 issue of *Science*, …"),
link the author phrase to the article's page on the journal site. The final
document does not carry the PMID; put it in the editorial note.

## Step 6 — Add an editorial note for the curator (recommended)

Curators screening candidates track a brief Pros/Cons note before drafting,
alongside a "How was Reactome used?" summary (see "The screening note pattern"
in `references/examples.md` for a real one, including which usages count
against a candidate).
Include one alongside your draft — it's not part of the published article,
just a decision aid:

- **How Reactome was used** — one or two sentences, the plain-language
  version of Step 1's findings.
- **Pros** — things that make this a strong candidate: profile/recency of the
  journal, how central Reactome was, whether specific pathways can be linked,
  audience relevance.
- **Cons** — things that weaken it: Reactome as one of many tools, no named
  pathways to link, Reactome absent from figures, an older or less
  prominent venue, anything that might make a curator hesitate.
- **Verification flags** — anywhere the paper contradicted the screening
  notes (wrong PMID, wrong model system, etc.), and anywhere you couldn't
  reach full text and had to draft around an unconfirmed detail. Name the
  specific claim and what you'd want a human to double-check, rather than
  a vague "some details unverified."

Don't let this section talk you into softening or inflating the actual
article text above — the article should be accurate regardless of how
promising the Cons list looks.

## Draft output

Deliver both versions plus the editorial note as one draft, clearly labelled
"SHORT VERSION" / "EXPANDED VERSION" / "EDITORIAL NOTES", with the citation,
DOI, PMID and corresponding authors above them, so a curator can review and
edit. Show it in the conversation; save a draft file to the month's folder only
if the curator asks. Then stop and wait for approval.

## Step 7 — Final document (after approval)

When a curator approves the wording, produce the final document. It drops the
editorial note and the publish-date placeholder (the date goes in at the HTML
step) and follows the layout in "The final document" in
`references/examples.md`.

1. Write the approved text as markdown with exactly these `## ` sections, in
   order:

   ```markdown
   ## Corresponding authors
   - Firstname Lastname email@institution ORCID: https://orcid.org/0000-…

   ## Citation
   F. Lastname et al., *Journal* Vol, article-or-pages (Year). DOI: 10.…/…

   ## Web link
   https://doi.org/10.…/…

   ## Short summary
   One paragraph.

   ## Long summary
   Three or four paragraphs, separated by blank lines.
   ```

   The citation follows the house form: initials before surnames, "et al."
   after the first author when there are more than two, italic journal, volume,
   article number or pages, year in parentheses, then the DOI.

2. Render it with the bundled script (standard library only):

   ```bash
   python3 build_spotlight_doc.py final.md SpotlightSummaries-<Surname><Year>.docx
   ```

   It writes Heading 1 for "Corresponding authors", "Short summary" and "Long
   summary", bold labels for "Citation" and "Web link", and real hyperlinks for
   every markdown link and URL. It prints the word counts; check them against
   the length bounds.

3. Save the .docx to that month's folder in
   `Outreach/Reactome Research Spotlight Impact Story/` (for example
   `2026-11_November/`), named `SpotlightSummaries-<FirstAuthorSurname><Year>.docx`.
   A curator opens it in Drive, where it can be kept as a Google Doc.

Remind the curator that converting the approved short summary into the Joomla
HTML block for the website is a separate step (the managing editor keeps it as
a comment on the "Short summary" heading of the final doc). It is not yet a
skill in this repo; don't attempt it as part of this one.
