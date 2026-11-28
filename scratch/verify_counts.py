import sqlite3

conn = sqlite3.connect('data/global_fx.db')
c = conn.cursor()
tables = [
    'countries', 'currencies', 'currency_usage', 'exchange_rate_providers',
    'official_exchange_rates', 'parallel_exchange_rates', 'fx_spreads',
    'crash_alerts', 'exchange_rate_snapshots', 'fx_anomalies',
    'telegram_subscribers', 'alert_settings', 'data_quality_logs', 'agent_reports'
]
for table in tables:
    c.execute(f"SELECT COUNT(*) FROM {table}")
    print(f"{table}: {c.fetchone()[0]} rows")

sample_isos = ('EGY', 'TUR', 'PAK', 'ARG', 'LBN', 'CUB', 'NGA')
c.execute(f"SELECT iso_alpha3, country_name_en, has_active_parallel_market FROM countries WHERE iso_alpha3 IN {sample_isos}")
print("\nSample audited parallel flags:")
for row in c.fetchall():
    print(row)
conn.close()
