#!/usr/bin/env python3
"""Show which sections of the WebBench UserGuide changed since the last guide update.

The UserGuide is the authoritative description of WebBench's screens and buttons. It is
public, in the curator-tool-frontend repository, and it changes with each deployment, so
it is a source of student-guide updates alongside the curator-list announcements.

    python3 userguide_diff.py --snapshots <dir>            # fetch live, compare with the latest snapshot
    python3 userguide_diff.py --snapshots <dir> --save     # ...and save the live copy as a new snapshot
    python3 userguide_diff.py --snapshots <dir> --show "Home page"   # unified diff of one section

Snapshots are saved as UserGuide-YYYY-MM-DD.md. Sections are split on '## ' and '### '
headings, with the numbering stripped so a renumbered section still matches.
Prints: sections added, removed and changed (with changed-line counts). Stdlib only.
"""
import argparse, datetime, difflib, glob, os, re, sys, urllib.request

URL = 'https://raw.githubusercontent.com/reactome/curator-tool-frontend/main/docs/UserGuide.md'
HEAD = re.compile(r'^(##{1,2}) (.+)$')


def key(title):
    """'8.4 Batch edit' / '3) Home page' -> 'batch edit' / 'home page'."""
    return re.sub(r'^[\d.]+\)?\s*', '', title).strip().lower()


def sections(text):
    out, cur, buf = {}, '(preamble)', []
    for line in text.splitlines():
        m = HEAD.match(line)
        if m:
            out[cur] = buf
            cur, buf = key(m.group(2)), []
        else:
            buf.append(line)
    out[cur] = buf
    return out


def fetch():
    req = urllib.request.Request(URL, headers={'User-Agent': 'reactome-curator-workflows'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode('utf-8')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--snapshots', required=True, help='folder of UserGuide-YYYY-MM-DD.md snapshots')
    ap.add_argument('--live', help='use this local file instead of fetching')
    ap.add_argument('--save', action='store_true', help='save the live copy as a new snapshot')
    ap.add_argument('--show', help='print a unified diff of the section with this title')
    a = ap.parse_args(argv)

    live = open(a.live, encoding='utf-8').read() if a.live else fetch()
    snaps = sorted(glob.glob(os.path.join(a.snapshots, 'UserGuide-*.md')))
    if not snaps:
        print('No earlier snapshot: everything is new. Use --save to start the series.')
    else:
        old_path = snaps[-1]
        old = open(old_path, encoding='utf-8').read()
        print(f'Comparing live ({URL}) with {os.path.basename(old_path)}')
        S0, S1 = sections(old), sections(live)
        if a.show:
            k = key(a.show)
            if k not in S0 and k not in S1:
                sys.exit(f'no section titled {a.show!r}')
            sys.stdout.writelines(difflib.unified_diff(
                [l + '\n' for l in S0.get(k, [])], [l + '\n' for l in S1.get(k, [])],
                f'{k} (snapshot)', f'{k} (live)'))
            return
        added = [k for k in S1 if k not in S0]
        removed = [k for k in S0 if k not in S1]
        changed = []
        for k in S1:
            if k in S0 and S0[k] != S1[k]:
                n = sum(1 for d in difflib.ndiff(S0[k], S1[k]) if d[:2] in ('+ ', '- '))
                changed.append((k, n))
        print(f'{len(added)} added, {len(removed)} removed, {len(changed)} changed')
        for k in added:
            print(f'  + {k}')
        for k in removed:
            print(f'  - {k}')
        for k, n in sorted(changed, key=lambda x: -x[1]):
            print(f'  ~ {k} ({n} lines)')
    if a.save:
        os.makedirs(a.snapshots, exist_ok=True)
        p = os.path.join(a.snapshots, f'UserGuide-{datetime.date.today().isoformat()}.md')
        with open(p, 'w', encoding='utf-8') as f:
            f.write(live)
        print('saved', p)


if __name__ == '__main__':
    main()
