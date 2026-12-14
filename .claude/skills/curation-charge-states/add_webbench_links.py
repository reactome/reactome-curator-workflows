"""Add WebBench links to the charge-state cleanup tracker.

Use curator.reactome.org (not newcurator.reactome.org). One hyperlink per cell; where a
cell lists several pathways, put the normal (non-disease) pathway first and link to it.

  events   -> https://curator.reactome.org/curatortool/event_view/instance/<dbId>
  entities -> https://curator.reactome.org/curatortool/schema_view/instance/<dbId>

Usage: python3 add_webbench_links.py TRACKER.xlsx NOT_PH73_SOURCE.json NORMAL_PATHWAYS.tsv OUT.xlsx

NOT_PH73_SOURCE.json is the source tab of wrong-form rows as the Sheets API returns it
({"values": [[...], ...]}, header first). NORMAL_PATHWAYS.tsv is query 4's result
(header line, then one dbId per line).

It writes a workbook whose tabs (L_mol, L_se, L_rx, L_dg, L_un) hold HYPERLINK formulas
in the same cells as the tracker. Upload it to Drive, copy each tab's formulas over the
tracker's ID columns (paste formulas only), then delete the helper tabs. Labels are the
IDs themselves (numbers), so COUNTIF/SUMIFS formulas that match on them still work.
Needs openpyxl.
"""
import json, sys, collections as C
from openpyxl import load_workbook, Workbook

BASE = 'https://curator.reactome.org/curatortool/'
EV, EN = BASE + 'event_view/instance/', BASE + 'schema_view/instance/'


def q(s):
    return s.replace('"', '""')


def link(base, i, label=None):
    if i in (None, ''):
        return None
    i = int(i)
    if label is None:
        return f'=HYPERLINK("{base}{i}",{i})'
    return f'=HYPERLINK("{base}{i}","{q(label)}")'


def main(tracker, source_json, normal_tsv, out_path):
    normal = {int(x) for x in open(normal_tsv).read().split()[1:]}
    wrong = [r + [''] * (11 - len(r)) for r in json.load(open(source_json))['values'][1:] if r and r[0]]
    rxse, dgp = C.defaultdict(dict), C.defaultdict(dict)
    for r in wrong:
        if r[8]:
            rxse[(int(r[1]), int(r[4]))][int(r[8])] = r[10]
        if r[7] and r[8]:
            dgp[int(r[7])][int(r[8])] = (r[10], r[9])
    live = load_workbook(tracker, data_only=True)
    out = Workbook(); out.remove(out.active)

    def rows(tab):
        for i, row in enumerate(live[tab].iter_rows(min_row=2, values_only=True), 2):
            if row[0] is None:
                break
            yield i, row

    t = out.create_sheet('L_mol')
    for i, row in rows('Molecule worklist'):
        t.cell(i, 5, link(EN, row[4])); t.cell(i, 8, link(EN, row[7]))
    t = out.create_sheet('L_se')
    for i, row in rows('SimpleEntity worklist'):
        t.cell(i, 1, link(EN, row[0]))
    t = out.create_sheet('L_rx')
    for i, row in rows('Affected reactions'):
        rid, se = int(row[1]), int(row[4])
        t.cell(i, 2, link(EV, rid)); t.cell(i, 5, link(EN, se))
        pw = sorted(rxse.get((rid, se), {}).items(), key=lambda kv: (kv[0] not in normal, kv[1]))
        if pw:
            t.cell(i, 10, link(EV, pw[0][0], '; '.join(n for _, n in pw)))
    t = out.create_sheet('L_dg')
    for i, row in rows('Diagrams'):
        d = int(row[0]); t.cell(i, 1, link(EN, d))
        pw = sorted(dgp[d].items(), key=lambda kv: (kv[0] not in normal, kv[1][0]))
        t.cell(i, 2, link(EV, pw[0][0], '; '.join(v[0] for _, v in pw)))
        t.cell(i, 3, ', '.join(v[1] for _, v in pw))
    t = out.create_sheet('L_un')
    for i, row in rows('Unmapped pool (raw)'):
        t.cell(i, 2, link(EV, row[1])); t.cell(i, 5, link(EN, row[4]))
        t.cell(i, 7, link(EN, row[6])); t.cell(i, 8, link(EV, row[7]))
    out.save(out_path)


if __name__ == '__main__':
    main(*sys.argv[1:5])
