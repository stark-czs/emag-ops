# scripts/campaign_finder.py
"""Campaign discovery and product matching. Answers: what can I enroll in?"""
import openpyxl, os, glob
from pathlib import Path
from profit_analyzer import load_products, load_pnl_data, calc_margin, color_label

EMAG_DIR = Path.home() / 'Desktop' / 'EMAG'

def find_campaign_files():
    downloads = Path.home() / 'Downloads'
    pattern = 'Offers proposal in Discount Campaign *'
    files = sorted(glob.glob(str(downloads / pattern)), reverse=True)
    return files

def parse_campaign_file(filepath):
    wb = openpyxl.load_workbook(filepath, data_only=True)
    camp_info = {}
    if 'Active campaigns' in wb.sheetnames:
        ws_c = wb['Active campaigns']
        for row in ws_c.iter_rows(min_row=6, values_only=True):
            if row[0]:
                camp_info['id'] = str(row[0]).strip()
                camp_info['name'] = str(row[1] or '').strip()
                camp_info['period'] = str(row[2] or '').strip()
                camp_info['min_discount'] = str(row[3] or '').strip()
    products = []
    if 'Offers' in wb.sheetnames:
        ws = wb['Offers']
        for row in ws.iter_rows(min_row=6, values_only=True):
            vid = str(row[5] or '').strip() if row[5] else ''
            if not vid: continue
            products.append({
                'ean': vid, 'pnk': str(row[3] or '').strip(),
                'part': str(row[4] or '').strip(),
                'name': str(row[0] or '')[:60],
                'perf': str(row[6] or '').strip(),
                'current_price': float(row[7]) if row[7] else 0,
                'current_stock': int(row[9]) if row[9] else 0,
                'max_campaign_price': float(row[14]) if row[14] else 0,
            })
    return camp_info, products

def match_with_existing(camp_products):
    store = load_products()
    matched = []
    for cp in camp_products:
        if cp['ean'] in store:
            sp = store[cp['ean']]
            margin_info = calc_margin(cp['ean'])
            matched.append({**cp,
                'store_price': sp['price'], 'store_stock': sp['stock'],
                'min_price': sp['min_price'],
                'margin': margin_info['margin_pct'] if margin_info else 0,
                'category': sp['cat'],
            })
    return matched

def recommend_price(ean, max_campaign_price, min_price, cmmp=None):
    if cmmp is None:
        products = load_products()
        cmmp = products.get(ean, {}).get('price', 0)
    cmmp_95 = round(cmmp * 0.95, 2)
    target = max(min_price, cmmp_95)
    final = min(target, max_campaign_price)
    return final

def find_available_campaigns():
    files = find_campaign_files()
    if not files:
        return [{'error': 'no campaign files found in Downloads'}]
    results = []
    for f in files[:3]:
        camp_info, camp_products = parse_campaign_file(f)
        matched = match_with_existing(camp_products)
        if camp_info and matched:
            results.append({
                'file': os.path.basename(f), 'campaign': camp_info,
                'products': matched, 'product_count': len(matched),
            })
    return results

if __name__ == '__main__':
    results = find_available_campaigns()
    for r in results:
        c = r['campaign']
        print(f"\n=== {c.get('name', 'Unknown')} (ID={c.get('id', '?')}) ===")
        print(f"  期限: {c.get('period', '?')}  |  产品: {r['product_count']}个")
        print(f"\n  {'GQ#':<9} {'表现':>10} {'现价':>7} {'最高可报':>8} {'利润率':>6} {'库存'}")
        print(f"  {'-'*55}")
        for p in r['products'][:15]:
            label, _ = color_label(p['margin'])
            print(f"  {p['part']:<9} {p['perf']:>10} {p['store_price']:>6.2f} {p['max_campaign_price']:>7.2f} {p['margin']:>5.1f}% {p['store_stock']:>5} {label}")
