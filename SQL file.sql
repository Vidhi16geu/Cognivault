

CREATE EXTENSION IF NOT EXISTS vector;


CREATE TABLE media (
    id SERIAL PRIMARY KEY,
    filename TEXT,
    path TEXT,
    type TEXT,
    metadata JSONB,
    embedding vector(128),
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

SELECT * FROM media;

CREATE INDEX IF NOT EXISTS media_embedding_hnsw
ON media
USING hnsw (embedding vector_l2_ops)
WITH (m = 16, ef_construction = 200);






