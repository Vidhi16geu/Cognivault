# 🔍 Cognivault: Content-Based Multimedia Search

A content-based multimedia retrieval system that allows users to search for similar images, videos, or audio files based on content using PostgreSQL with pgvector extension.

## 🚀 Features

- **Content-Based Search**: Find similar media files using vector embeddings, not just filenames
- **PostgreSQL Integration**: Uses pgvector extension for efficient vector similarity search
- **HNSW Indexing**: Fast similarity search with optimized indexing
- **Beautiful Modern UI**: Stunning web interface with animations and responsive design
- **AI-Powered Matching**: Visual similarity detection using precomputed embeddings
- **Drag & Drop Upload**: Intuitive file upload with drag-and-drop support

## 📋 Prerequisites

- Python 3.8 or higher
- PostgreSQL 12+ with pgvector extension installed
- Database `cognivault` set up with the `media` table (see `DBMS PBL/cognivault.sql`)

## 🛠️ Installation

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Ensure PostgreSQL is running** with the `cognivault` database:
   - Database: `cognivault`
   - User: `postgres`
   - Password: `root`
   - Host: `localhost`
   - Port: `5433`

3. **Verify database setup:**
   - Run `DBMS PBL/cognivault.sql` to create the table and index
   - Load embeddings using `DBMS PBL/load_embeddings_from_csv.py`

## 🎯 Usage

1. **Start the Flask web application:**
   ```bash
   python app.py
   ```
   The app will be available at `http://localhost:5000`

2. **Upload an image:**
   - Drag and drop an image file onto the upload area, or
   - Click "browse" to select an image file (.jpg, .png, etc.)
   - The uploaded image will be displayed in a preview card

3. **Search for similar content:**
   - Click the "🔍 Search by Content (AI-based)" button
   - The system will:
     - Extract the filename
     - Retrieve the corresponding embedding from the database
     - Perform a vector similarity search
     - Display the top 5 most similar media items in beautiful result cards

## 📊 Database Schema

The `media` table structure:
- `id`: SERIAL PRIMARY KEY
- `filename`: TEXT
- `path`: TEXT
- `type`: TEXT (image, video, audio)
- `metadata`: JSONB
- `embedding`: vector(128)
- `uploaded_at`: TIMESTAMP

## 🔧 Technical Details

- **Vector Embeddings**: 128-dimensional feature vectors
- **Similarity Metric**: L2 distance (Euclidean)
- **Index Type**: HNSW (Hierarchical Navigable Small World)
- **Search Algorithm**: Approximate Nearest Neighbor (ANN) search

## 📝 Notes

- The system matches uploaded files by filename to retrieve embeddings
- Ensure uploaded image filenames exist in the database
- The similarity search uses the `<->` operator from pgvector for efficient vector comparison

