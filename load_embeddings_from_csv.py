import psycopg2
import pandas as pd
import json

# Database connection parameters
DB_NAME = "cognivault"
DB_USER = "postgres"
DB_PASSWORD = "root"
DB_HOST = "localhost"
DB_PORT = "5433"

TABLE_NAME = "media"
CSV_FILE = "video_embeddings_128.csv"  # Path to your CSV

# Connect to PostgreSQL
conn = psycopg2.connect(
    dbname=DB_NAME,
    user=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT
)
cur = conn.cursor()
print("✅ Connected successfully!")

# Load CSV
df = pd.read_csv(CSV_FILE)

# Insert data row by row
for _, row in df.iterrows():
    # Convert metadata column to JSON string if it exists
    metadata_json = json.dumps(row['metadata']) if 'metadata' in df.columns else None
    
    # Convert embedding to string format accepted by pgvector
    embedding_str = None
    if 'embedding' in df.columns:
        # embedding must be a list of numbers
        embedding_list = row['embedding']
        # If stored as string in CSV, convert to list
        if isinstance(embedding_list, str):
            embedding_list = [float(x) for x in embedding_list.strip('[]').split(',')]
        embedding_str = embedding_list

    cur.execute(
        f"""
        INSERT INTO {TABLE_NAME} (filename, path, type, metadata, embedding)
        VALUES (%s, %s, %s, %s, %s::vector)
        """,
        (
            row.get('filename'),
            row.get('path'),
            row.get('type'),
            metadata_json,
            embedding_str
        )
    )

# Commit and close
conn.commit()
cur.close()
conn.close()
print("✅ Data inserted successfully!")
