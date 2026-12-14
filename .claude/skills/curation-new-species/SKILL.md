---
name: curation-new-species
description: >
  Turn a request to add one or more species to Reactome or Plant Reactome (usually an
  email) into a WebBench checklist that holds only the steps gk_central shows are still
  needed: NCBI cross-references, higher taxa and Species, in build order, reusing
  everything that already exists. Checks the NCBI lineage, finds the lowest taxon already
  in gk_central, follows Reactome's own pattern for which intermediate taxa to create,
  picks templates and an unused abbreviation, and writes the checklist as an .xlsx with a
  status column. Use for "add species X to Reactome", "new species for PR projections",
  "make the species checklist for this email". Proposes only; never writes to gk_central.
---

# New species: WebBench checklist

A request comes in to add species to gk_central, for example new species for Plant
Reactome (PR) projections. The result is a checklist a curator follows in WebBench. Check
gk_central first so that anything already there is reused, not created again.

Worked example: the December 2026 addition of *Lablab purpureus* (LPU) and
*Sphenostylis stenocarpa* (SST) for a PR release created two NCBI cross-references per
species, the genus Taxa Lablab [10008473] and Sphenostylis [10008475] under Phaseoleae
[6811593], and the two Species [10008476, 10008478].

No agents: this is about ten small queries in sequence, each depending on the last.

## Private configuration (optional)

`REACTOME_NEW_SPECIES_CONFIG` (default `~/.config/reactome/new-species/`) may hold a
`local.md` naming who gets the handoff for each kind of request (for PR, the projection
pipeline contact) and where to save checklists. Without it, ask the user who gets the
handoff and save the checklist in the current folder. Never copy a contact or an email
into this repository.

## What it needs

- The `gk-central` MCP server (`/analysis-reactome-mcp`): `read_neo4j_cypher`.
- `WebFetch` (or Bash) access to `eutils.ncbi.nlm.nih.gov` for the NCBI lineage.
- A Gmail connector if the request is an email to find; otherwise the user pastes it.
- Python 3 with `openpyxl` for `build_checklist.py`.

## 1. Read the request

Pull out each species' scientific name and NCBI taxid (look up a missing taxid), the
purpose (PR projections, a human pathway, a virus or pathogen), who gets the handoff, and
any deadline. **If a name and its taxid don't match on NCBI, stop and ask.**

## 2. Get the NCBI lineage

Fetch every species' full lineage, with taxid and rank for each node:

    https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=taxonomy&id=<taxid,taxid>

Keep the genus taxid and the taxid of every named node above it.

## 3. Check gk_central

Fixed references: the NCBI Taxonomy ReferenceDatabase is dbId **72810**. `Species` nodes
also carry the `Taxon` label, so `t:Taxon` matches both.

**3a. How current is the copy?** gk-central is a nightly copy and can lag WebBench by a
day or more. Record the newest edit and put it on the checklist:
```cypher
MATCH (ie:InstanceEdit) RETURN ie.displayName ORDER BY ie.dbId DESC LIMIT 1
```

**3b. Look up every lineage taxid**, species up to root (params `{"ids": ["35936", ...]}`):
```cypher
UNWIND $ids AS id
OPTIONAL MATCH (x:DatabaseIdentifier {identifier: id})-[:referenceDatabase]->(:ReferenceDatabase {dbId: 72810})
OPTIONAL MATCH (t)-[:crossReference]->(x) WHERE t:Taxon
RETURN id, x.dbId AS xrefDbId, t.dbId AS taxonDbId, t.schemaClass AS cls, t.displayName AS name
```
- `taxonDbId` set: the taxon exists. The lowest existing node is the **anchor**; nothing
  at or above it is created.
- `xrefDbId` set, `taxonDbId` empty: the cross-reference exists without a taxon. Reuse it.
- both empty: it has to be created (subject to 3d).

**3c. Name fallback**, for taxa saved without a cross-reference and half-finished saves
(params `{"pattern": "(?i).*(Lablab|Sphenostylis).*"}`, the genus and species names):
```cypher
MATCH (s) WHERE (s:Species OR s:Taxon) AND any(n IN coalesce(s.name,[]) WHERE n =~ $pattern)
RETURN labels(s), s.dbId, s.displayName, s.name, size([(x)-[:species]->(s) | x]) AS referrers
```
A match with an empty name or no referrers may be an orphaned failed save (for example
an empty *Oryza sativa*, dbId 9996463). Flag it on the checklist; never use it as a parent.

**3d. Follow Reactome's pattern below the anchor.** See what hangs off it:
```cypher
MATCH (c)-[:superTaxon]->(a:Taxon {dbId: $anchor}) RETURN c.schemaClass, c.dbId, c.displayName LIMIT 30
```
Reactome usually skips NCBI's unnamed and unranked clades: Vigna, Cajanus and Phaseolus
link straight to Phaseoleae [6811593], with no taxa for the clades NCBI puts between them.
Create only the intermediate nodes the siblings show; usually just the genus Taxon, if
missing, and the Species.

**3e. Templates.** For each class to create, pick the closest existing relative (same
tribe or family) as the model, and dump it to show which slots it fills:
```cypher
MATCH (s {dbId: $template})-[r]-(o) RETURN type(r), startNode(r)=s AS outgoing, labels(o), o.dbId, o.displayName
```
Legume fallbacks: Species *Vigna unguiculata* [9823415], genus Taxon Cajanus [9029866],
cross-reference NCBI Taxonomy:3917 [9823407].

**3f. Abbreviation.** Genus initial plus two letters of the epithet (*Lablab purpureus*
gives LPU). Check that nothing uses it:
```cypher
MATCH (s:Species) WHERE s.abbreviation IN $abbrevs RETURN s.abbreviation, s.displayName
```

## 4. What a curator enters, and what they don't

- **DatabaseIdentifier:** `identifier` (the taxid) and `referenceDatabase` = [72810]. Not
  `url` or `databaseName`; the build fills those.
- **Taxon (genus or higher):** `name`, `superTaxon`, `crossReference`.
- **Species:** `name` (the scientific name only, as the others have), `abbreviation`,
  `superTaxon`, `crossReference`.
- **No `taxId` anywhere.** It is computed from the NCBI cross-reference when the graph is
  built; new entries have none until then. That is expected, not a bug.

## 5. Build the checklist, with only the needed steps

Write a spec JSON (format in `build_checklist.py`) and run:

    python3 build_checklist.py spec.json -o "<PR|Reactome> species addition checklist – <species>.xlsx"

Title `<PR|Reactome> species addition checklist – <species names>`; the "checked" line
gives the date and the newest InstanceEdit; the anchor line gives the anchor and [72810].
Leave out every row whose instance exists, and where a step is dropped because the
instance exists, put its dbId in the values of the steps that point to it.

**WebBench labels** below are from the WebBench UserGuide
(`https://raw.githubusercontent.com/reactome/curator-tool-frontend/main/docs/UserGuide.md`)
as of December 2026. If a label in a row looks wrong, check it there.

0. **Prep.** Toolbar → **Default person** → pick your own Person. Confirm the staged
   New/Updated/Deleted counts are 0/0/0. In Schema View, search each new name and
   identifier and expect nothing (if something turns up, reuse it and mark that create
   step Skipped). Open the anchor and [72810] by dbId to confirm them.
1. **NCBI cross-references.** One row per missing DatabaseIdentifier: Schema View → the
   **Add** icon next to DatabaseIdentifier in the class tree; type `identifier`; set
   `referenceDatabase` from the slot's action menu with **Set via Selection** → [72810].
   Name the model cross-reference. Then a **commit** row: open the staged panel →
   **New Instances** → select → **commit**. If **Matches Found** appears, that instance was
   not committed: choose **Use a DB instance instead**, pick the match, **Apply**. Record
   the dbIds.
2. **Higher taxa (genus and up).** One row per missing Taxon, top-down. Class **Taxon,
   not Species**. Fill `name`; set `superTaxon` and `crossReference` with **Set/Add via
   Selection**, pointing at the dbIds from earlier rows. Then a commit row.
3. **Species.** One row per Species: `name`, `abbreviation`, `superTaxon` (the genus
   from phase 2, or an existing one), `crossReference`. Then a commit row.
4. **Verify and hand off.**
   - Reopen every new instance by dbId and check each slot against the earlier rows; each
     cross-reference points to [72810]. Don't check for taxId.
   - Run the verify query below. The copy may not show today's commits until the next
     nightly refresh: if it is empty, check the staged panel first, then rerun tomorrow.
   - Hand off: for PR, send the projection contact each Species' dbId, taxid and
     abbreviation. Adding the species to the projection pipeline is their side.

Verify query (params: the species names and the anchor dbId):
```cypher
MATCH (s:Species) WHERE s.displayName IN $names
OPTIONAL MATCH p=(s)-[:superTaxon*]->(:Taxon {dbId: $anchor})
OPTIONAL MATCH (s)-[:crossReference]->(x)-[:referenceDatabase]->(r)
RETURN s.dbId, s.abbreviation, x.identifier AS ncbi, r.dbId AS refDb, [n IN nodes(p) | n.displayName] AS chain
```
Expect one row per species, refDb 72810, and a chain ending at the anchor.

## 6. Reply

Briefly: what exists and is reused; how many instances will be created, by class; any
data-quality flags (orphaned records, name-only matches, abbreviation clashes); the copy's
date; and the checklist's path. Offer to draft the handoff email to the requester or the
projection contact. Never send it without a yes.
