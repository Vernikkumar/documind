from sentence_transformers import SentenceTransformer
from endee import Endee

client = Endee()
client.set_base_url('http://localhost:8080/api/v1')
embedder = SentenceTransformer('all-MiniLM-L6-v2')
INDEX_NAME = "documind_kb"

def retrieve_and_answer(query: str):
    try:
        index = client.get_index(name=INDEX_NAME)
    except Exception as e:
        return "Knowledge base is empty. Please upload documents first.", []
        
    query_vector = embedder.encode(query).tolist()
    
    results = index.query(vector=query_vector, top_k=3)
    
    contexts = []
    sources = []
    
    for result in results:
        # Result could be an object or dict depending on python SDK implementation
        if isinstance(result, dict) and 'meta' in result:
            contexts.append(result['meta'].get('text', ''))
            sources.append(result['meta'].get('source', ''))
        else:
            meta = getattr(result, 'meta', {})
            if hasattr(meta, 'get'):
                contexts.append(meta.get('text', ''))
                sources.append(meta.get('source', ''))
            else:
                # Direct attribute access if meta is an object
                contexts.append(getattr(meta, 'text', ''))
                sources.append(getattr(meta, 'source', ''))
            
    if not contexts:
        return "No relevant information found in the knowledge base.", []
        
    combined_context = "\n\n".join(contexts)
    answer = f"**Based on semantic search in the knowledge base, here is the most relevant information:**\n\n{combined_context}"
    
    return answer, list(set(sources))
