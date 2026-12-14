#!/usr/bin/env python3
"""Parse GO's edit file for obsolete terms and obsoletion candidates.

go-edit.obo on the go-ontology master branch is the authoritative source for obsolete
status and replacements: it is ahead of the public GO release, OLS and QuickGO.

    python3 go_edit_sweep.py --out sweep.json                 # download, then parse
    python3 go_edit_sweep.py --obo go-edit.obo --out sweep.json   # parse a local copy
    python3 go_edit_sweep.py --sweep sweep.json --details 0034045,0006468
        # for the few IDs gk_central says Reactome uses: status, replaced_by and consider
        # with GO's current names, and the replacement IDs to run usage query 1 on

Writes JSON:
  {"source": url or path, "data_version": "...", "fetched": "YYYY-MM-DD",
   "obsolete":   {"0098620": {"name": "...", "replaced_by": ["..."], "consider": ["..."]}},
   "candidates": {"0043915": {"name": "..."}},
   "names": {"0022414": "..."},          # current GO names of every replaced_by/consider target
   "ids_for_usage_query": [...digit-only IDs: obsolete + candidates...]}
IDs are digits only, as gk_central stores them in GO_Term.identifier.
Prints counts. Stdlib only.
"""
import argparse, datetime, json, os, sys, tempfile, urllib.request

URL = 'https://raw.githubusercontent.com/geneontology/go-ontology/master/src/ontology/go-edit.obo'
CANDIDATE = 'gocheck_obsoletion_candidate'


def digits(go_id):
    go_id = go_id.strip().split()[0]
    return go_id[3:] if go_id.startswith('GO:') else None


def parse(lines):
    out_obs, out_cand, names, version = {}, {}, {}, ''
    term = None

    def flush(t):
        if not t or not t.get('id'):
            return
        names[t['id']] = t.get('name', '')
        if t.get('obsolete'):
            out_obs[t['id']] = {'name': t.get('name', ''), 'replaced_by': t['replaced_by'],
                                'consider': t['consider']}
        elif t.get('candidate'):
            out_cand[t['id']] = {'name': t.get('name', '')}

    for raw in lines:
        line = raw.rstrip('\n')
        if line.startswith('['):
            flush(term)
            term = {'replaced_by': [], 'consider': []} if line == '[Term]' else None
            continue
        if term is None:
            if line.startswith('data-version:'):
                version = line.split(':', 1)[1].strip()
            continue
        if line.startswith('id: '):
            term['id'] = digits(line[4:])
        elif line.startswith('name: '):
            term['name'] = line[6:]
        elif line == 'is_obsolete: true':
            term['obsolete'] = True
        elif line.startswith('replaced_by: '):
            d = digits(line[13:])
            if d:
                term['replaced_by'].append(d)
        elif line.startswith('consider: '):
            d = digits(line[10:])
            if d:
                term['consider'].append(d)
        elif line.startswith('subset: ') and line[8:].split()[0] == CANDIDATE:
            term['candidate'] = True
    flush(term)
    wanted = {i for v in out_obs.values() for i in v['replaced_by'] + v['consider']}
    return out_obs, out_cand, {i: names.get(i, '') for i in wanted}, version


def details(sweep, ids):
    """Report status and replacements for the used IDs only."""
    obs, cand, names = sweep['obsolete'], sweep['candidates'], sweep['names']
    follow = set()
    for i in ids:
        if i in obs:
            o = obs[i]
            fmt = lambda xs: ', '.join(f'GO:{x} {names.get(x, "?")}' for x in xs) or 'none'
            kind = ('single replacement' if len(o['replaced_by']) == 1 and not o['consider']
                    else 'curator review (consider only, several, or none)')
            print(f'GO:{i} OBSOLETE "{o["name"]}" | replaced_by: {fmt(o["replaced_by"])} | '
                  f'consider: {fmt(o["consider"])} | {kind}')
            follow |= set(o['replaced_by'] + o['consider'])
        elif i in cand:
            print(f'GO:{i} OBSOLETION CANDIDATE "{cand[i]["name"]}"')
        else:
            print(f'GO:{i} not obsolete and not a candidate in this edit file')
    if follow:
        print('\nRun usage query 1 on the replacement IDs: ' + json.dumps(sorted(follow)))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--obo', help='local go-edit.obo (default: download from GitHub)')
    ap.add_argument('--out')
    ap.add_argument('--sweep', help='a sweep JSON written earlier (for --details)')
    ap.add_argument('--details', help='comma-separated digit-only GO IDs')
    a = ap.parse_args(argv)
    if a.details:
        if not a.sweep:
            ap.error('--details needs --sweep')
        with open(a.sweep) as f:
            details(json.load(f), [x.strip().removeprefix('GO:') for x in a.details.split(',') if x.strip()])
        return
    if not a.out:
        ap.error('--out is required')

    src = a.obo
    if not src:
        tmp = tempfile.mkdtemp(prefix='go-edit-')
        src = os.path.join(tmp, 'go-edit.obo')
        req = urllib.request.Request(URL, headers={'User-Agent': 'reactome-curator-workflows'})
        with urllib.request.urlopen(req, timeout=120) as r, open(src, 'wb') as f:
            f.write(r.read())
    with open(src, encoding='utf-8') as f:
        obs, cand, names, version = parse(f)
    if not obs:
        sys.exit(f'no obsolete terms parsed from {src}: is it go-edit.obo?')

    res = {'source': a.obo or URL, 'data_version': version,
           'fetched': datetime.date.today().isoformat(),
           'obsolete': obs, 'candidates': cand, 'names': names,
           'ids_for_usage_query': sorted(set(obs) | set(cand))}
    with open(a.out, 'w') as f:
        json.dump(res, f)
    print(f'{len(obs)} obsolete terms, {len(cand)} obsoletion candidates '
          f'({version or "no data-version"}); wrote {a.out}')


if __name__ == '__main__':
    main()
