# scripts/inventory_alert.py
"""Inventory turnover analysis. Answers: what's sitting too long?"""
from profit_analyzer import load_products, load_pnl_data, load_costs, calc_margin
from db import get_db

P_DAYS = 30
SLOW_THRESHOLD = 90
DEAD_THRESHOLD = 0

def analyze_inventory():
    products = load_products()
    pnl = load_pnl_data()
    costs = load_costs()

    results = []
    for ean, prod in products.items():
        stock = prod['stock']
        if stock <= 0 and ean not in pnl:
            continue

        pd = pnl.get(ean, {'qty': 0, 'sales': 0, 'net': 0})
        sold = pd['qty']
        daily_rate = sold / P_DAYS if sold > 0 else 0
        turnover_days = round(stock / daily_rate) if daily_rate > 0 else (999 if stock > 0 else 0)

        cost_ron = costs.get(ean, {}).get('cost_ron', 0)
        stock_value = prod['price'] * stock
        margin_info = calc_margin(ean)

        status = 'healthy'
        if stock == 0:
            status = 'oos'
        elif sold == 0:
            status = 'dead'
        elif turnover_days > SLOW_THRESHOLD:
            status = 'slow'
        elif turnover_days > 45:
            status = 'watch'

        results.append({
            'ean': ean, 'part': prod['part'], 'name': prod['name'],
            'category': prod['cat'], 'price': prod['price'],
            'stock': stock, 'sold_30d': sold,
            'turnover_days': turnover_days,
            'stock_value': round(stock_value, 0),
            'status': status,
            'margin': margin_info['margin_pct'] if margin_info else 0,
        })

    return sorted(results, key=lambda x: x['stock_value'], reverse=True)

def get_clearance_items():
    conn = get_db()
    rows = conn.execute('SELECT ean, reason FROM clearance_items').fetchall()
    conn.close()
    return {r['ean']: r['reason'] for r in rows}

def add_clearance_item(ean, reason='不补货'):
    conn = get_db()
    conn.execute('INSERT OR REPLACE INTO clearance_items (ean, reason) VALUES (?, ?)', (ean, reason))
    conn.commit()
    conn.close()

if __name__ == '__main__':
    results = analyze_inventory()
    clearance = get_clearance_items()

    print(f"\n=== 滞销品 (周转>{SLOW_THRESHOLD}天) ===")
    slow = [r for r in results if r['status'] == 'slow']
    if slow:
        print(f"{'GQ#':<9} {'库存':>5} {'30d销':>5} {'周转天':>7} {'库存值':>8} {'利润率':>6}")
        print('-' * 55)
        for r in slow[:15]:
            print(f"{r['part']:<9} {r['stock']:>5} {r['sold_30d']:>5} {r['turnover_days']:>6}天 {r['stock_value']:>7.0f}RON {r['margin']:>5.0f}%")

    print(f"\n=== 死库存 (零销量) ===")
    dead = [r for r in results if r['status'] == 'dead']
    if dead:
        print(f"{'GQ#':<9} {'库存':>5} {'库存值':>8} {'利润率':>6}")
        print('-' * 45)
        for r in dead:
            clear_tag = ' [清仓不补]' if r['ean'] in clearance else ''
            print(f"{r['part']:<9} {r['stock']:>5} {r['stock_value']:>7.0f}RON {r['margin']:>5.0f}%{clear_tag}")

    total_slow_val = sum(r['stock_value'] for r in results if r['status'] in ('slow', 'dead'))
    print(f"\n总滞销资金占用: {total_slow_val:.0f}RON")
