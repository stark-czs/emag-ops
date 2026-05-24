# scripts/db.py
"""Shared SQLite database for EMAG Ops. All data stays local."""
import sqlite3, os
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / 'data' / 'emag_ops.db'

def get_db():
    os.makedirs(DB_PATH.parent, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS daily_pnl (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            ean TEXT NOT NULL,
            product_name TEXT,
            quantity INTEGER DEFAULT 0,
            sales REAL DEFAULT 0,
            commission REAL DEFAULT 0,
            fbe_fees REAL DEFAULT 0,
            net_revenue REAL DEFAULT 0,
            order_id TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_pnl_date ON daily_pnl(date);
        CREATE INDEX IF NOT EXISTS idx_pnl_ean ON daily_pnl(ean);

        CREATE TABLE IF NOT EXISTS products (
            ean TEXT PRIMARY KEY,
            part_number TEXT,
            pnk TEXT,
            name TEXT,
            category TEXT,
            sale_price REAL DEFAULT 0,
            stock INTEGER DEFAULT 0,
            min_price REAL DEFAULT 0,
            max_price REAL DEFAULT 0,
            cmmp_30days REAL,
            smart_deals_price REAL,
            status INTEGER DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS costs (
            ean TEXT PRIMARY KEY,
            purchase_price_rmb REAL DEFAULT 0,
            freight_rmb REAL DEFAULT 0,
            total_cost_rmb REAL DEFAULT 0,
            total_cost_ron REAL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS daily_ads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            campaign_name TEXT,
            cost REAL DEFAULT 0,
            impressions INTEGER DEFAULT 0,
            clicks INTEGER DEFAULT 0,
            ctr REAL DEFAULT 0,
            cpc REAL DEFAULT 0,
            orders INTEGER DEFAULT 0,
            order_value REAL DEFAULT 0,
            roas REAL DEFAULT 0,
            acos REAL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS campaigns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            campaign_id TEXT NOT NULL,
            name TEXT,
            start_date TEXT,
            end_date TEXT,
            min_discount REAL,
            products_count INTEGER DEFAULT 0,
            submitted_count INTEGER DEFAULT 0,
            success_count INTEGER DEFAULT 0,
            import_id TEXT
        );

        CREATE TABLE IF NOT EXISTS daily_kpi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT UNIQUE NOT NULL,
            total_orders INTEGER DEFAULT 0,
            total_sales REAL DEFAULT 0,
            total_net REAL DEFAULT 0,
            total_ad_cost REAL DEFAULT 0,
            total_profit REAL DEFAULT 0,
            margin_pct REAL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS clearance_items (
            ean TEXT PRIMARY KEY,
            reason TEXT,
            added_date TEXT DEFAULT CURRENT_DATE
        );
    ''')
    conn.commit()
    return conn

FX_RATE = 0.625  # 1 RMB = 0.625 RON

def rmb_to_ron(rmb):
    """Convert RMB cost to RON."""
    return rmb * FX_RATE if rmb else 0
