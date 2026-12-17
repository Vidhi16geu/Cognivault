import pandas as pd
import json

df = pd.read_csv("media_embeddings.csv")  # your original CSV

def truncate_embedding(embedding_str):
    # Convert string to list
    embedding_list = [float(x) for x in embedding_str.strip('[]').split(',')]
    # Keep only first 128 numbers
    return str(embedding_list[:128])

if 'embedding' in df.columns:
    df['embedding'] = df['embedding'].apply(truncate_embedding)

# Save new CSV
df.to_csv("media_embeddings_128.csv", index=False)
print("✅ CSV fixed with 128-dimension embeddings!")
