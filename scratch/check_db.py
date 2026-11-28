import sqlite3

conn = sqlite3.connect('data/global_fx.db')
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = [r[0] for r in cursor.fetchall()]
print('Existing tables in DB:', tables)
for t in ['exchange_rate_providers', 'countries', 'currencies', 'official_exchange_rates', 'parallel_exchange_rates', 'crash_alerts']:
    if t in tables:
        cursor.execute(f"PRAGMA table_info({t});")
        cols = [r[1] for r in cursor.fetchall()]
        print(f'{t} cols:', cols)
conn.close()
