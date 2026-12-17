import psycopg2
from pgvector.psycopg2 import register_vector

DB_URL = "postgresql://postgres:root@localhost:5433/cognivault"

try:
    conn = psycopg2.connect(DB_URL)
    print("✅ Connected successfully to 'cognivault'")
    register_vector(conn)
    print("✅ Vector type found and registered successfully!")
except Exception as e:
    print("❌ Error:", e)
finally:
    if 'conn' in locals():
        conn.close()
