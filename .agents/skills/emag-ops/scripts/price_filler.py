# scripts/price_filler.py
"""Fill campaign XLSX with optimized prices. Generates upload-ready file."""
import openpyxl, os, shutil
from datetime import datetime
from pathlib import Path
from campaign_finder import find_available_campaigns, recommend_price
from profit_analyzer import calc_margin, color_label

EMAG_DIR = Path.home() / 'Desktop' / 'EMAG'

def fill_campaign(campaign_index=0, only_profitable=True):
    results = find_available_campaigns()
    if not results or 'error' in results[0]:
        return {'error': 'no campaigns available'}
    r = results[campaign_index]
    camp = r['campaign']
    products = r['products']
    src = Path.home() / 'Downloads' / r['file']
    out_name = f"campaign_{camp['id']}_submit_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
    out_path = EMAG_DIR / out_name
    wb = openpyxl.load_workbook(src)
    ws = wb['Offers']
    filled = 0
    skipped_margin = 0
    skipped_min_price = 0
    report = []

    sheet_map = {}
    for row_idx in range(6, ws.max_row + 1):
        vid = str(ws.cell(row=row_idx, column=6).value or '').strip()
        if vid: sheet_map[vid] = row_idx

    for p in products:
        ean = p['ean']
        if ean not in sheet_map: continue
        row_idx = sheet_map[ean]
        if only_profitable and p['margin'] < 35 and p['margin'] >= 0:
            skipped_margin += 1
            continue
        cmmp = float(ws.cell(row=row_idx, column=9).value or p['current_price'])
        recommended = recommend_price(ean, p['max_campaign_price'], p.get('min_price', 0), cmmp)
        if recommended < p.get('min_price', 0):
            skipped_min_price += 1
            continue
        ws.cell(row=row_idx, column=13, value=recommended)
        ws.cell(row=row_idx, column=14, value=int(p['current_stock']))
        filled += 1

        label, _ = color_label(p['margin'])
        report.append({
            'part': p['part'], 'ean': ean,
            'old_price': p['current_price'], 'new_price': recommended,
            'discount_pct': round((1 - recommended/p['current_price'])*100, 1),
            'stock': p['current_stock'], 'margin': p['margin'], 'label': label,
        })

    if filled > 0:
        wb.save(str(out_path))

    return {
        'campaign': camp, 'filled': filled,
        'skipped_margin': skipped_margin, 'skipped_min_price': skipped_min_price,
        'output': str(out_path), 'report': report,
    }

if __name__ == '__main__':
    result = fill_campaign(only_profitable=False)
    if 'error' in result:
        print(f"Error: {result['error']}")
    else:
        print(f"\n活动: {result['campaign']['name']}")
        print(f"已填: {result['filled']}个产品")
        print(f"跳过(利润率): {result['skipped_margin']}个产品")
        print(f"跳过(min_price): {result['skipped_min_price']}个产品")
        print(f"输出: {result['output']}")
        print(f"\n详细:")
        for r in result.get('report', [])[:20]:
            print(f"  {r['part']} {r['old_price']:.2f}→{r['new_price']:.2f}RON ({r['discount_pct']:.1f}%) 利润率{r['margin']:.0f}% {r['label']}")
