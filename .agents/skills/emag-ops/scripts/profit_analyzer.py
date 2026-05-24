# scripts/profit_analyzer.py
"""Profit calculation engine. Answers: what's my real margin?"""
import openpyxl
from db import get_db, FX_RATE
from pathlib import Path

EMAG_DIR = Path.home() / 'Desktop' / 'EMAG'

def load_costs(cost_file=None):
    """Load procurement costs from the 进货明细表."""
    if cost_file is None:
        cost_file = EMAG_DIR / 'eMAG平台进货明细表.xlsx'
    wb = openpyxl.load_workbook(cost_file, data_only=True)
    ws = wb['订货情况表']
    costs = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        ean = str(row[5] or '').strip()
        if not ean: continue
        try:
            unit_p = float(row[9]) if row[9] else 0
            total_c = float(row[25]) if row[25] else 0
        except: continue
        cost_rmb = total_c if total_c > 0 else unit_p
        if cost_rmb > 0:
            costs[ean] = {'cost_rmb': cost_rmb, 'cost_ron': round(cost_rmb * FX_RATE, 2)}
    return costs

def load_pnl_data():
    """Load P&L from database, return per-product aggregates."""
    conn = get_db()
    rows = conn.execute('''
        SELECT ean, SUM(quantity) as qty, SUM(sales) as sales, SUM(net_revenue) as net
        FROM daily_pnl GROUP BY ean
    ''').fetchall()
    conn.close()
    return {r['ean']: {'qty': r['qty'], 'sales': r['sales'], 'net': r['net']} for r in rows}

def load_products():
    """Load current product data from the price_stock template."""
    f = EMAG_DIR / 'emag_price_stock_template.xlsx'
    if not f.exists():
        return {}
    wb = openpyxl.load_workbook(f, data_only=True)
    ws = wb['Offers']
    products = {}
    for row in ws.iter_rows(min_row=6, values_only=True):
        vid = str(row[6] or '').strip()
        if not vid: continue
        products[vid] = {
            'part': str(row[4] or '').strip(),
            'name': str(row[0] or '')[:60],
            'cat': str(row[1] or '').strip(),
            'price': float(row[7]) if row[7] else 0,
            'stock': int(row[15]) if row[15] else 0,
            'min_price': float(row[21]) if row[21] else 0,
            'sd_price': float(row[11]) if row[11] else None,
            'status': int(row[13]) if row[13] else 0,
        }
    return products

def calc_margin(ean, price=None):
    """Calculate profit margin for a product. Uses actual P&L net ratio."""
    costs = load_costs()
    pnl = load_pnl_data()
    products = load_products()

    cd = costs.get(ean, {}).get('cost_ron', 0)
    pd = pnl.get(ean, {'qty': 0, 'sales': 0, 'net': 0})
    prod = products.get(ean, {})

    sell_price = price or prod.get('price', 0)
    if sell_price <= 0:
        return None

    if pd['sales'] > 0 and pd['qty'] > 0:
        net_ratio = pd['net'] / pd['sales']
    else:
        net_ratio = 0.67  # ~33% platform fee

    net_rev = sell_price * net_ratio
    profit = net_rev - cd
    margin = (profit / sell_price) * 100

    return {
        'ean': ean,
        'part': prod.get('part', '?'),
        'name': prod.get('name', '?'),
        'sell_price': sell_price,
        'cost_rmb': costs.get(ean, {}).get('cost_rmb', 0),
        'cost_ron': cd,
        'net_revenue': round(net_rev, 2),
        'profit': round(profit, 2),
        'margin_pct': round(margin, 1),
        'qty_sold': pd['qty'],
        'stock': prod.get('stock', 0),
        'category': prod.get('cat', '?'),
    }

def get_all_margins():
    """Get margins for all products with cost data."""
    products = load_products()
    results = []
    for ean in products:
        m = calc_margin(ean)
        if m: results.append(m)
    return sorted(results, key=lambda x: x['margin_pct'], reverse=True)

def color_label(margin):
    """Traffic light label for margin."""
    if margin >= 35: return 'green', '✓ 可报'
    if margin >= 20: return 'yellow', '⚠️ 谨慎'
    if margin >= 0:  return 'orange', '⚠️ 低利润'
    return 'red', '❌ 亏本'

if __name__ == '__main__':
    results = get_all_margins()
    print(f"产品利润率排行 ({len(results)}个产品):\n")
    print(f"{'GQ#':<9} {'利润率':>7} {'售价':>7} {'成本RON':>7} {'毛利':>7} {'销量':>5} {'库存':>5}")
    print('-' * 60)
    for r in results:
        label, _ = color_label(r['margin_pct'])
        print(f"{r['part']:<9} {r['margin_pct']:>6.1f}% {r['sell_price']:>6.1f} {r['cost_ron']:>6.1f} {r['profit']:>6.1f} {r['qty_sold']:>5} {r['stock']:>5} {label}")
