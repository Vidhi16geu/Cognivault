import pandas as pd

# Path to your original video embeddings CSV
INPUT_FILE = "video_embeddings.csv"
OUTPUT_FILE = "video_embeddings_128.csv"

# Load the original CSV
df = pd.read_csv(INPUT_FILE)

def truncate_embedding(embedding_str):
    # Convert the embedding string like "[0.12, 0.34, ...]" into a Python list
    embedding_list = [float(x) for x in embedding_str.strip('[]').split(',')]
    # Keep only the first 128 numbers
    truncated = embedding_list[:128]
    # Convert back to string format
    return str(truncated)

# Apply the conversion only if an 'embedding' column exists
if 'embedding' in df.columns:
    df['embedding'] = df['embedding'].apply(truncate_embedding)
    print("✅ Truncated embedding columns to 128 dimensions.")
else:
    print("⚠️ No 'embedding' column found in CSV!")

# Save the modified file
df.to_csv(OUTPUT_FILE, index=False)
print(f"✅ Saved fixed CSV as '{OUTPUT_FILE}'")
