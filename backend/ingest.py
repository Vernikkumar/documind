import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
from endee import Endee, Precision
import uuid

# Initialize Endee client
client = Endee()
client.set_base_url('http://localhost:8080/api/v1')

embedder = SentenceTransformer('all-MiniLM-L6-v2')

INDEX_NAME = "documind_kb"
DIMENSION = 384

def get_or_create_index():
    try:
        # We will try INT8 as it is in the docs, or try without precision if it fails
        client.create_index(
            name=INDEX_NAME, 
            dimension=DIMENSION, 
            space_type="cosine", 
            precision=Precision.FLOAT32
        )
    except Exception as e:
        # Index probably exists or error
        print(f"Index creation note: {e}")
    return client.get_index(name=INDEX_NAME)

def process_and_ingest(file_path: str):
    with open(file_path, 'r', encoding='utf-8') as f:
        text = f.read()

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        length_function=len,
        is_separator_regex=False,
    )
    
    chunks = text_splitter.split_text(text)
    
    index = get_or_create_index()
    
    records = []
    for chunk in chunks:
        vector = embedder.encode(chunk).tolist()
        records.append({
            "id": str(uuid.uuid4()),
            "vector": vector,
            "meta": {
                "text": chunk,
                "source": os.path.basename(file_path)
            }
        })
        
    # Upsert to Endee
    index.upsert(records)
    return len(records)
