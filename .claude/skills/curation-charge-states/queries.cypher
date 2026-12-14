// gk_central (Neo4j) queries for /curation-charge-states.
// Run through the gk-central MCP server (read_neo4j_cypher). All are read-only.
// ChEBI numbers are passed as strings with no "CHEBI:" prefix.
// Return rows, not collect() over a long UNWIND: the MCP server has returned an empty
// result for that shape.

// 1. ReferenceMolecule lookup by ChEBI number, with how many SimpleEntities use each.
//    Params: {"ids": ["28815", "157750", ...]}
//    Use: does the target RM exist? (Target RM action). Is the current RM used by
//    SimpleEntities outside the batch? (Old RM action: obsolete only if not.)
UNWIND $ids AS cid
OPTIONAL MATCH (r:ReferenceMolecule {identifier: cid})
OPTIONAL MATCH (se:SimpleEntity)-[:referenceEntity]->(r)
RETURN cid, collect(DISTINCT r.dbId) AS rm, collect(DISTINCT r.name[0]) AS nm, count(DISTINCT se) AS nSE;

// 2. Where each wrong-form molecule sits in each affected reaction: input, output, catalyst.
//    Searches inside complexes and sets (hasComponent, hasMember, hasCandidate,
//    repeatedUnit), 6 levels deep.
//    Params: {"rx": [reaction dbIds], "ids": [wrong-form ChEBI numbers]}
//    Tier rule: both input and output, or catalyst only -> A (reference swap)
//               input only or output only               -> B (rebalance against Rhea)
//               on tier_c_exceptions.tsv                -> C (never auto-swap)
//               none of the three                       -> A, flagged "Not found as input, output or catalyst"
UNWIND $rx AS rid
MATCH (r:ReactionLikeEvent {dbId: rid})
WITH r
CALL { WITH r
  MATCH (r)-[:input]->(:PhysicalEntity)-[:hasComponent|hasMember|hasCandidate|repeatedUnit*0..6]->(:SimpleEntity)-[:referenceEntity]->(m:ReferenceMolecule)
  WHERE m.identifier IN $ids RETURN collect(DISTINCT m.identifier) AS ins }
CALL { WITH r
  MATCH (r)-[:output]->(:PhysicalEntity)-[:hasComponent|hasMember|hasCandidate|repeatedUnit*0..6]->(:SimpleEntity)-[:referenceEntity]->(m:ReferenceMolecule)
  WHERE m.identifier IN $ids RETURN collect(DISTINCT m.identifier) AS outs }
CALL { WITH r
  OPTIONAL MATCH (r)-[:catalystActivity]->(:CatalystActivity)-[:physicalEntity]->(:PhysicalEntity)-[:hasComponent|hasMember|hasCandidate|repeatedUnit*0..6]->(:SimpleEntity)-[:referenceEntity]->(m:ReferenceMolecule)
  WHERE m.identifier IN $ids RETURN collect(DISTINCT m.identifier) AS cats }
RETURN r.dbId AS r, r.displayName AS name, ins AS i, outs AS o, cats AS c;

// 3. Release-QA check: every SimpleEntity whose ChEBI ID has a different pH 7.3 form.
//    Params: {"pairs": [[current_chebi, ph73_chebi], ...]} from Rhea's
//    chebi_pH7_3_mapping.tsv (https://ftp.expasy.org/databases/rhea/tsv/chebi_pH7_3_mapping.tsv)
UNWIND $pairs AS p
MATCH (se:SimpleEntity)-[:referenceEntity]->(r:ReferenceMolecule {identifier: p[0]})
WHERE p[0] <> p[1]
RETURN se.dbId AS se, se.displayName AS name, r.dbId AS rm, 'CHEBI:' + p[0] AS current, 'CHEBI:' + p[1] AS ph73;

// 4. Normal (non-disease) pathways among a list, for ordering pathway lists and
//    choosing which one a tracker cell links to.
//    Params: {"ids": [pathway dbIds]}
UNWIND $ids AS pid
MATCH (p:Pathway {dbId: pid})
WHERE NOT EXISTS((p)-[:disease]->())
RETURN p.dbId AS n ORDER BY n;

// 5. Duplicate check: SimpleEntities on the target RM with the same name and compartment
//    as an SE about to be repointed. A hit means the swap creates a duplicate to merge.
//    Params: {"pairs": [[se_dbId, target_chebi], ...]}
UNWIND $pairs AS p
MATCH (se:SimpleEntity {dbId: p[0]})-[:compartment]->(c:Compartment)
MATCH (dup:SimpleEntity)-[:referenceEntity]->(:ReferenceMolecule {identifier: p[1]})
WHERE dup.dbId <> se.dbId AND dup.name[0] = se.name[0]
  AND EXISTS((dup)-[:compartment]->(c))
RETURN se.dbId AS se, dup.dbId AS duplicate, dup.displayName AS name;

// 6. The ChEBI ReferenceDatabase instance, for new ReferenceMolecules in the staging file.
MATCH (d:ReferenceDatabase) WHERE 'ChEBI' IN d.name
RETURN d.dbId AS dbId, d.displayName AS displayName;
