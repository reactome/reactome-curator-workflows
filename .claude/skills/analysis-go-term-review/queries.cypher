// gk_central (Neo4j) queries for /analysis-go-term-review. All read-only; run through the
// gk-central MCP server (read_neo4j_cypher).
//
// GO terms are GO_Term nodes (GO_MolecularFunction, GO_BiologicalProcess,
// GO_CellularComponent; Compartment is also a GO_CellularComponent). The GO ID is in
// `identifier`, digits only with no "GO:" prefix (e.g. "0098620"); `accession` is empty.
// Nearly all of GO is loaded, so a term EXISTING in gk_central does not mean Reactome
// USES it: only incoming curation relationships count.

// 1. Usage check: classify a list of GO IDs as USED / LOADED ONLY / NOT IN GK_CENTRAL.
//    Params: {"ids": ["0098620", "0043915"]}
//    A row with dbId null is NOT IN GK_CENTRAL; rel null is LOADED ONLY.
//    For a term named without an ID, find it first with a displayName match.
UNWIND $ids AS id
OPTIONAL MATCH (g:GO_Term {identifier: id})
OPTIONAL MATCH (x)-[r]->(g)
  WHERE NOT type(r) IN ['created','modified','modifiedList','instanceOf','componentOf','hasPart','surroundedBy','regulate','positivelyRegulate','negativelyRegulate','renderedInstance']
WITH id, g, type(r) AS rel, x
OPTIONAL MATCH (rle)-[:catalystActivity]->(x)
  WHERE rel='activity' AND NOT rle:CatalystActivityReference
WITH id, g, rel, coalesce(rle, x) AS user
RETURN id, g.schemaClass AS cls, g.displayName AS name, g.dbId AS dbId, rel,
       count(DISTINCT user) AS n_users,
       collect(DISTINCT user.schemaClass + ':' + toString(user.dbId) + ':' + coalesce(user.stId,'-') + ':' + user.displayName)[0..20] AS sample
ORDER BY id;

// 2a. Sweep: every term obsolete in go-edit.obo (GitHub master) that Reactome curation uses.
//     Neo4j loads the file itself, so the ~10,000 obsolete IDs never pass through the chat.
LOAD CSV FROM 'https://raw.githubusercontent.com/geneontology/go-ontology/master/src/ontology/go-edit.obo' AS row FIELDTERMINATOR '\t'
WITH linenumber() AS ln, row[0] AS l
WHERE l STARTS WITH 'id: GO:' OR l STARTS WITH 'name: obsolete '
WITH collect(CASE WHEN l STARTS WITH 'id: ' THEN [toString(ln), substring(l,7)] END) AS idpairs,
     collect(CASE WHEN l STARTS WITH 'name: ' THEN ln END) AS obsln
WITH apoc.map.fromPairs(idpairs) AS m, obsln
UNWIND obsln AS o
WITH m[toString(o-1)] AS id WHERE id IS NOT NULL
WITH collect(id) AS obsids
MATCH (g:GO_Term)<-[r]-(x)
  WHERE g.identifier IN obsids AND type(r) IN ['activity','goBiologicalProcess','compartment','goCellularComponent','goMolecularFunction']
OPTIONAL MATCH (rle)-[:catalystActivity]->(x)
  WHERE type(r)='activity' AND NOT rle:CatalystActivityReference
WITH g, type(r) AS rel, coalesce(rle,x) AS u
WITH g, rel, collect(DISTINCT coalesce(u.stId, toString(u.dbId))) AS users
RETURN g.identifier AS id, g.displayName AS gk_name, rel, size(users) AS n,
       size([s IN users WHERE s STARTS WITH 'R-HSA']) AS n_hsa, users[0..10] AS sample
ORDER BY n_hsa DESC, id;

// 2b. Sweep: obsoletion candidates (subset gocheck_obsoletion_candidate) Reactome uses.
//     Each subset line is mapped to the nearest id line above it; in the file the subset
//     line is at most ~13 lines below its id, so an 80-line look-back is safe.
LOAD CSV FROM 'https://raw.githubusercontent.com/geneontology/go-ontology/master/src/ontology/go-edit.obo' AS row FIELDTERMINATOR '\t'
WITH linenumber() AS ln, row[0] AS l
WHERE l STARTS WITH 'id: GO:' OR l = 'subset: gocheck_obsoletion_candidate'
WITH collect(CASE WHEN l STARTS WITH 'id: ' THEN [toString(ln), substring(l,7)] END) AS idpairs,
     collect(CASE WHEN l STARTS WITH 'subset: ' THEN ln END) AS cl
WITH apoc.map.fromPairs(idpairs) AS m, cl
UNWIND cl AS c
WITH [k IN range(c-1, c-80, -1) WHERE m[toString(k)] IS NOT NULL | m[toString(k)]][0] AS id
WHERE id IS NOT NULL
WITH collect(DISTINCT id) AS cids
MATCH (g:GO_Term)<-[r]-(x)
  WHERE g.identifier IN cids AND type(r) IN ['activity','goBiologicalProcess','compartment','goCellularComponent','goMolecularFunction']
OPTIONAL MATCH (rle)-[:catalystActivity]->(x)
  WHERE type(r)='activity' AND NOT rle:CatalystActivityReference
WITH g, type(r) AS rel, coalesce(rle,x) AS u
WITH g, rel, collect(DISTINCT coalesce(u.stId, toString(u.dbId))) AS users
RETURN g.identifier AS id, g.displayName AS gk_name, rel, size(users) AS n,
       size([s IN users WHERE s STARTS WITH 'R-HSA']) AS n_hsa
ORDER BY n_hsa DESC, id;
