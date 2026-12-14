#!/usr/bin/env python3
"""Write the new-species WebBench checklist as an .xlsx a curator can work through.

Input: a checklist spec JSON written by the skill (format below). Output: one workbook
with the title block, a frozen header row, a Status dropdown on every task row, and
commit rows shaded so the phase boundaries stand out. Upload it to Google Sheets to
share it.

Spec:
{
  "title": "PR species addition checklist – Lablab purpureus, Sphenostylis stenocarpa",
  "checked": "Checked against gk_central on 2026-12-14 (snapshot through Stephan, R, 2026-12-13)",
  "anchor": "Anchor: Phaseoleae [6811593]; NCBI Taxonomy ReferenceDatabase [72810]",
  "rows": [
    {"phase": "0 Prep", "task": "...", "instructions": "...", "values": "...",
     "notes": "", "commit": false, "status": "To do"}
  ]
}
"status" defaults to "To do"; "commit": true shades the row.

Usage:
    python3 build_checklist.py spec.json -o "<title>.xlsx"
Needs openpyxl.
"""
import argparse, json, sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

STATUSES = ['To do', 'In progress', 'Done', 'Blocked', 'Skipped']
HEADER = ['#', 'Phase', 'Task', 'Status', 'New dbId', 'WebBench instructions',
          'Values to enter', 'Notes']
WIDTHS = [5, 16, 38, 13, 11, 60, 44, 36]
RULE = 'Build top-down; commit each phase before starting the next; record each new dbId in column E.'
NAVY = PatternFill('solid', fgColor='1F3864')
COMMIT = PatternFill('solid', fgColor='FFF2CC')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('spec')
    ap.add_argument('-o', '--out', required=True)
    a = ap.parse_args(argv)
    with open(a.spec) as f:
        s = json.load(f)
    for k in ('title', 'checked', 'anchor', 'rows'):
        if not s.get(k):
            sys.exit(f'spec is missing {k!r}')
    for i, r in enumerate(s['rows'], 1):
        if not r.get('phase') or not r.get('task'):
            sys.exit(f'row {i}: phase and task are required')
        if r.get('status', 'To do') not in STATUSES:
            sys.exit(f'row {i}: status must be one of {STATUSES}')

    wb = Workbook()
    ws = wb.active
    ws.title = 'Checklist'
    ws['A1'] = s['title']
    ws['A1'].font = Font(bold=True, size=14, color='1F3864')
    ws['A2'] = f"{s['checked']}. {s['anchor']}"
    ws['A3'] = RULE
    ws['A3'].font = Font(italic=True)
    for c, h in enumerate(HEADER, 1):
        cell = ws.cell(4, c, h)
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = NAVY
    for c, w in enumerate(WIDTHS, 1):
        ws.column_dimensions[chr(64 + c)].width = w

    dv = DataValidation(type='list', formula1='"' + ','.join(STATUSES) + '"', allow_blank=False)
    ws.add_data_validation(dv)
    wrap = Alignment(wrap_text=True, vertical='top')
    for n, r in enumerate(s['rows'], 1):
        row = 4 + n
        vals = [n, r['phase'], r['task'], r.get('status', 'To do'), '',
                r.get('instructions', ''), r.get('values', ''), r.get('notes', '')]
        for c, v in enumerate(vals, 1):
            cell = ws.cell(row, c, v)
            cell.alignment = wrap
            if r.get('commit'):
                cell.fill = COMMIT
        if r.get('commit'):
            ws.cell(row, 3).font = Font(bold=True)
        dv.add(f'D{row}')
    ws.freeze_panes = 'A5'
    wb.save(a.out)
    print(f'wrote {a.out}: {len(s["rows"])} rows')


if __name__ == '__main__':
    main()
