import sqlite3

conn = sqlite3.connect('data/global_fx.db')
c = conn.cursor()

c.execute("SELECT COUNT(*) FROM countries")
total_countries = c.fetchone()[0]

c.execute("SELECT territory_type, COUNT(*) FROM countries GROUP BY territory_type")
territory_breakdown = c.fetchall()

c.execute("SELECT region, COUNT(*) FROM countries GROUP BY region ORDER BY COUNT(*) DESC")
region_breakdown = c.fetchall()

c.execute("SELECT COUNT(*) FROM currencies")
total_currencies = c.fetchone()[0]

c.execute("SELECT iso_alpha3, country_name_ar, country_name_en FROM countries WHERE has_active_parallel_market = 1")
parallel_countries = c.fetchall()

print(f"Total Countries: {total_countries}")
print(f"Territory breakdown: {territory_breakdown}")
print(f"Region breakdown: {region_breakdown}")
print(f"Total Currencies: {total_currencies}")
print(f"Parallel Market Countries ({len(parallel_countries)}): {parallel_countries}")

conn.close()
