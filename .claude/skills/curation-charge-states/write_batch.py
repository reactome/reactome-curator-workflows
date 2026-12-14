#!/usr/bin/env python3
"""Turn an approved-for-WebBench batch spec into the files a curator loads and works through.

Input: a batch spec JSON written by the orchestrator (format below).
Output, in --out-dir:

  <BATCH>_staging.md   new ReferenceMolecules, in the staging markdown format of
                       ../curation-gap-fill/staging_from_md.py
  <BATCH>.json         that file converted to a WebBench "Load staged instances" JSON
                       (validated against the bundled domain model)
  <BATCH>_edits.md     the edits to EXISTING instances, as a checklist with a WebBench
                       link per instance: SimpleEntity repoints, H+ changes per reaction,
                       and ReferenceMolecule obsoletions with their replacement

Why two parts: the WebBench staging format is confirmed for new instances only. Editing
an existing instance through updatedInstances needs that instance's full current
attribute set, and a stale copy committed later could overwrite a colleague's edits. So
edits to existing instances are listed for the curator to make in WebBench until the
updatedInstances format is confirmed.

Batch spec:
{
  "batch_id": "PILOT-01",
  "chebi_db": {"dbId": 114984, "displayName": "ChEBI"},          # query 6
  "new_rms": [{"key": "rm-157750", "chebi": "CHEBI:157750",
               "name": "heparan sulfate polyanion", "formula": "..."}],
  "repoints": [{"se": 190915, "se_name": "HS [extracellular region]",
                "old_rm": 1666990, "new_rm": 123 | "@rm-157750"}],
  "h_changes": [{"reaction": 5654560, "reaction_name": "...", "side": "input|output",
                 "delta": -1, "rhea": "RHEA:12345"}],
  "obsoletions": [{"old_rm": 1666990, "old_name": "HS", "replacement": 123 | "@rm-157750"}],
  "notes": ["free text shown at the top of the checklist"]
}

Usage:
    python3 write_batch.py batch.json --out-dir <batch folder>
    python3 write_batch.py batch.json --out-dir <batch folder> --check   # validate only

Stdlib only.
"""
import argparse, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STAGING = os.path.join(HERE, '..', 'curation-gap-fill', 'staging_from_md.py')
BASE = 'https://curator.reactome.org/curatortool/'
EV, EN = BASE + 'event_view/instance/', BASE + 'schema_view/instance/'
CHEBI_RE = re.compile(r'^CHEBI:(\d+)$')
KEY_RE = re.compile(r'^[A-Za-z0-9_.:\-]+$')


def fail(msg):
    print('BATCH SPEC REJECTED: ' + msg, file=sys.stderr)
    sys.exit(1)


def q(s):
    return str(s).replace('\\', '\\\\').replace('"', '\\"')


def rm_ref(v, keys, names):
    """An RM in the checklist: an existing dbId (linked) or a staged @key."""
    if isinstance(v, str) and v.startswith('@'):
        if v[1:] not in keys:
            fail(f'{v} is not one of new_rms')
        return f'the staged new RM **{names[v[1:]]}** ({v})'
    return f'[{int(v)}]({EN}{int(v)})'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('spec')
    ap.add_argument('--out-dir', required=True)
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args(argv)
    with open(a.spec) as f:
        s = json.load(f)

    bid = s.get('batch_id') or fail('batch_id missing')
    if not re.match(r'^[A-Za-z0-9_\-]+$', bid):
        fail('batch_id may hold letters, digits, - and _ only')
    new = s.get('new_rms', [])
    keys, names = set(), {}
    for r in new:
        if not KEY_RE.match(r.get('key', '')):
            fail(f'bad key {r.get("key")!r}')
        if not CHEBI_RE.match(r.get('chebi', '')):
            fail(f'{r["key"]}: chebi must look like CHEBI:12345')
        if not r.get('name'):
            fail(f'{r["key"]}: name missing')
        keys.add(r['key']); names[r['key']] = r['name']
    if new and not s.get('chebi_db', {}).get('dbId'):
        fail('chebi_db (query 6) is required when new_rms is not empty')
    for k in ('repoints', 'h_changes', 'obsoletions'):
        if not isinstance(s.get(k, []), list):
            fail(f'{k} must be a list')
    for h in s.get('h_changes', []):
        if h.get('side') not in ('input', 'output') or not isinstance(h.get('delta'), int) or not h['delta']:
            fail(f'h_change on {h.get("reaction")}: side must be input/output and delta a non-zero integer')
    old_obs = {o['old_rm'] for o in s.get('obsoletions', [])}
    for p in s.get('repoints', []):
        if p['old_rm'] == p['new_rm']:
            fail(f'SE {p["se"]}: old and new RM are the same')

    os.makedirs(a.out_dir, exist_ok=True)
    out = lambda n: os.path.join(a.out_dir, f'{bid}{n}')

    # 1. staging markdown + JSON for new RMs
    if new:
        db = s['chebi_db']
        md = [f'# {bid}: new ReferenceMolecules (pH 7.3 forms)', '']
        for r in new:
            num = CHEBI_RE.match(r['chebi']).group(1)
            md += [f'### @{r["key"]} ReferenceMolecule',
                   f'- name: {r["name"]}',
                   f'- identifier: {num}',
                   f'- referenceDatabase: #{int(db["dbId"])} "{q(db["displayName"])}" ReferenceDatabase']
            if r.get('formula'):
                md.append(f'- formula: {r["formula"]}')
            md.append('')
        staging = out('_staging.check.md' if a.check else '_staging.md')
        with open(staging, 'w') as f:
            f.write('\n'.join(md))
        cmd = [sys.executable, STAGING, staging] + (['--check'] if a.check else ['-o', out('.json')])
        rc = subprocess.run(cmd).returncode
        if a.check:
            os.remove(staging)
        if rc:
            sys.exit(rc)

    # 2. checklist for edits to existing instances
    L = [f'# {bid}: edits to make in WebBench', '',
         'Make these after loading `' + f'{bid}.json' + '` (if there is one) with "Load staged '
         'instances from a local file". Tick each box as you go. Then run the diagram '
         'validator and send the batch for review.', '']
    for n in s.get('notes', []):
        L.append(f'> {n}')
    if s.get('notes'):
        L.append('')
    if s.get('repoints'):
        L += ['## 1. Repoint SimpleEntities', '',
              'For each SimpleEntity, set `referenceEntity` to the new ReferenceMolecule.', '']
        for p in s['repoints']:
            L.append(f'- [ ] SE [{int(p["se"])}]({EN}{int(p["se"])}) {p.get("se_name", "")}: '
                     f'referenceEntity {rm_ref(p["old_rm"], keys, names)} → {rm_ref(p["new_rm"], keys, names)}')
        L.append('')
    if s.get('h_changes'):
        L += ['## 2. Proton balance', '',
              'Add (+) or remove (−) H+ on the side shown, to match the Rhea reaction.', '']
        for h in s['h_changes']:
            sign = f'+{h["delta"]}' if h['delta'] > 0 else str(h['delta'])
            L.append(f'- [ ] Reaction [{int(h["reaction"])}]({EV}{int(h["reaction"])}) '
                     f'{h.get("reaction_name", "")}: H+ {sign} on the {h["side"]} side'
                     + (f' ({h["rhea"]})' if h.get('rhea') else ''))
        L.append('')
    if s.get('obsoletions'):
        L += ['## 3. Obsolete old ReferenceMolecules', '',
              'Only after every repoint above is done. Delete with reason "obsolete" and set '
              'replacementInstanceDB_ID, so the old form cannot be reused. A replacement that is '
              'a staged new RM has no real DB_ID until it is committed: commit it first, then '
              'obsolete.', '']
        for o in s['obsoletions']:
            L.append(f'- [ ] RM {rm_ref(o["old_rm"], keys, names)} {o.get("old_name", "")}: '
                     f'replacement {rm_ref(o["replacement"], keys, names)}')
        L.append('')
    if a.check:
        print(f'check: {len(new)} new RMs, {len(s.get("repoints", []))} repoints, '
              f'{len(s.get("h_changes", []))} H+ changes, {len(old_obs)} obsoletions; nothing written')
        return
    with open(out('_edits.md'), 'w') as f:
        f.write('\n'.join(L))
    print('wrote', out('_edits.md'))


if __name__ == '__main__':
    main()
