from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn
import shutil
import os

from backend.ingest import process_and_ingest
from backend.retrieval import retrieve_and_answer

app = FastAPI(title="DocuMind API")

os.makedirs("uploads", exist_ok=True)

class QueryRequest(BaseModel):
    query: str

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    file_path = f"uploads/{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        chunks_count = process_and_ingest(file_path)
        return JSONResponse(content={"message": f"Successfully ingested {chunks_count} chunks from {file.filename}."})
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/ask")
async def ask_question(request: QueryRequest):
    try:
        answer, sources = retrieve_and_answer(request.query)
        return {"answer": answer, "sources": sources}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
