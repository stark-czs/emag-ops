# scripts/daily_sync.py
"""Daily data synchronization. Run once per day to update all data sources."""
import openpyxl, sqlite3, os
from datetime import datetime, timedelta
from pathlib import Path
from db import get_db, init_db, rmb_to_ron

EMAG_DIR = Path.home() / 'Desktop' / 'EMAG'

def sync_pnl():
    """Import latest P&L Excel into database."""
    pnl_files = sorted(EMAG_DIR.glob('profit_and_loss_details_*.xlsx'), reverse=True)
    if not pnl_files:
        print("No P&L file found")
        return 0

    wb = openpyxl.load_workbook(pnl_files[0], data_only=True)
    ws = wb['Worksheet']
    conn = get_db()

    existing = conn.execute('SELECT MAX(date) FROM daily_pnl').fetchone()[0]
    count = 0

    for row in ws.iter_rows(min_row=2, values_only=True):
        ds = str(row[0] or '').strip()
        ean = str(row[4] or '').strip()
        if not ds or not ean: continue
        try:
            dt = datetime.strptime(ds, '%d/%m/%Y').strftime('%Y-%m-%d')
        except:
            try: dt = datetime.strptime(ds, '%Y-%m-%d').strftime('%Y-%m-%d')
            except: continue
        if existing and dt <= existing:
            continue
        try:
            qty = int(row[10]) if row[10] else 0
            sales = float(row[11]) if row[11] else 0
            comm = float(row[15]) if row[15] else 0
            net = float(row[22]) if row[22] else 0
        except: continue

        conn.execute('''INSERT INTO daily_pnl (date, ean, product_name, quantity, sales, commission, net_revenue, order_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
            (dt, ean, str(row[8] or '')[:60], qty, sales, comm, net, str(row[2] or '')))
        count += 1

    conn.commit()
    conn.close()
    print(f"P&L: {count} rows imported from {pnl_files[0].name}")
    return count

def sync_products():
    """Import current product data from price_stock template."""
    f = EMAG_DIR / 'emag_price_stock_template.xlsx'
    if not f.exists():
        print("Product template not found")
        return 0

    wb = openpyxl.load_workbook(f, data_only=True)
    ws = wb['Offers']
    conn = get_db()
    count = 0

    for row in ws.iter_rows(min_row=6, values_only=True):
        vid = str(row[6] or '').strip()
        if not vid: continue
        try:
            conn.execute('''INSERT OR REPLACE INTO products VALUES (?,?,?,?,?,?,?,?,?,?,?,?)''', (
                vid, str(row[4] or ''), str(row[3] or ''),
                str(row[0] or '')[:60], str(row[1] or ''),
                float(row[7]) if row[7] else 0,
                int(row[15]) if row[15] else 0,
                float(row[21]) if row[21] else 0,
                float(row[22]) if row[22] else 0,
                float(row[10]) if row[10] else None,
                float(row[11]) if row[11] else None,
                int(row[13]) if row[13] else 0,
            ))
            count += 1
        except: pass

    conn.commit()
    conn.close()
    print(f"Products: {count} synced")
    return count

def sync_costs():
    """Import procurement costs."""
    f = EMAG_DIR / 'eMAG平台进货明细表.xlsx'
    if not f.exists():
        print("Cost file not found")
        return 0

    wb = openpyxl.load_workbook(f, data_only=True)
    ws = wb['订货情况表']
    conn = get_db()
    count = 0

    for row in ws.iter_rows(min_row=2, values_only=True):
        ean = str(row[5] or '').strip()
        if not ean: continue
        try:
            unit_p = float(row[9]) if row[9] else 0
            freight = float(row[18]) if row[18] else 0
            total_c = float(row[25]) if row[25] else 0
        except: continue

        cost_rmb = total_c if total_c > 0 else unit_p
        if cost_rmb <= 0: continue

        conn.execute('''INSERT OR REPLACE INTO costs VALUES (?,?,?,?,?)''', (
            ean, unit_p, freight, cost_rmb, round(cost_rmb * 0.625, 2)
        ))
        count += 1

    conn.commit()
    conn.close()
    print(f"Costs: {count} synced")
    return count

def compute_daily_kpi():
    today = datetime.now().strftime('%Y-%m-%d')
    conn = get_db()

    today_pnl = conn.execute('''SELECT SUM(quantity) as orders, SUM(sales) as sales, SUM(net_revenue) as net
        FROM daily_pnl WHERE date = ?''', (today,)).fetchone()

    all_pnl = conn.execute('''SELECT SUM(quantity) as orders, SUM(sales) as sales, SUM(net_revenue) as net
        FROM daily_pnl''').fetchone()

    conn.execute('''INSERT OR REPLACE INTO daily_kpi (date, total_orders, total_sales, total_net, total_ad_cost, total_profit, margin_pct)
        VALUES (?,?,?,?,?,?,?)''', (
        today, all_pnl['orders'] or 0, round(all_pnl['sales'] or 0, 2),
        round(all_pnl['net'] or 0, 2), 0, 0, 0,
    ))
    conn.commit()
    conn.close()

    return {
        'today_orders': today_pnl['orders'] or 0,
        'today_sales': today_pnl['sales'] or 0,
        'all_sales': all_pnl['sales'] or 0,
    }

def daily_sync():
    """Run full daily sync."""
    print(f"=== EMAG Ops Daily Sync [{datetime.now().strftime('%Y-%m-%d %H:%M')}] ===")
    init_db()
    sync_pnl()
    sync_products()
    sync_costs()
    kpi = compute_daily_kpi()
    print(f"\n今日: {kpi['today_orders']}单 {kpi['today_sales']:.0f}RON")
    print(f"累计: {kpi['all_sales']:.0f}RON")
    return kpi

if __name__ == '__main__':
    daily_sync()
