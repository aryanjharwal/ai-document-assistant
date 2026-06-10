from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from pypdf import PdfReader
from openai import OpenAI
import chromadb
import io
import os
import uuid

app = FastAPI(title="AI Document Assistant")

documents = {}

chroma_client = chromadb.Client()
collection = chroma_client.get_or_create_collection(name="documents")


def chunk_text(text: str, chunk_size: int = 500) -> list[str]:
    return [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]


def create_embedding(text: str) -> list[float]:
    api_key = os.getenv("OPENAI_API_KEY")
    client = OpenAI(api_key=api_key)
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text,
    )
    return response.data[0].embedding


@app.get("/")
def root():
    return {"message": "Hello World",
           "owner": "Aryan",
           "status": "Building MVP"}


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    contents = await file.read()

    reader = PdfReader(io.BytesIO(contents))
    num_pages = len(reader.pages)

    extracted_text = ""
    for page in reader.pages:
        extracted_text += page.extract_text() or ""

    document_id = str(uuid.uuid4())
    documents[document_id] = extracted_text

    chunks = chunk_text(extracted_text)
    if chunks:
        embeddings = [create_embedding(chunk) for chunk in chunks]
        collection.add(
            ids=[f"{document_id}_chunk_{i}" for i in range(len(chunks))],
            embeddings=embeddings,
            documents=chunks,
            metadatas=[{"document_id": document_id, "chunk_number": i} for i in range(len(chunks))],
        )

    return {
        "document_id": document_id,
        "filename": file.filename,
        "num_pages": num_pages,
        "chunks_stored": len(chunks) if chunks else 0,
        "text_preview": extracted_text[:500],
    }
class SummarizeRequest(BaseModel):
    text: str


class AskRequest(BaseModel):
    document_id: str
    question: str


@app.post("/ask")
def ask(request: AskRequest):
    if request.document_id not in documents:
        raise HTTPException(status_code=404, detail=f"Document '{request.document_id}' not found.")

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="OPENAI_API_KEY is not configured.")

    question_embedding = create_embedding(request.question)

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=3,
        where={"document_id": request.document_id},
    )

    retrieved_chunks = results["documents"][0] if results["documents"] else []
    retrieved_metadatas = results["metadatas"][0] if results["metadatas"] else []
    context = "\n\n".join(retrieved_chunks)

    prompt = (
        "Answer ONLY using the provided context.\n"
        "If the answer is not present in the context, "
        "say that the information is not available.\n\n"
        f"Context:\n{context}\n\n"
        f"Question:\n{request.question}"
    )

    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
    )

    answer = response.choices[0].message.content.strip()

    sources = [
        {"chunk_number": meta["chunk_number"], "text": chunk}
        for meta, chunk in zip(retrieved_metadatas, retrieved_chunks)
    ]

    return {
        "document_id": request.document_id,
        "question": request.question,
        "answer": answer,
        "sources": sources,
    }


@app.post("/summarize")
def summarize(request: SummarizeRequest):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="OPENAI_API_KEY is not configured.")

    client = OpenAI(api_key=api_key)

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a helpful assistant. Summarize the following text "
                    "in exactly 3 to 5 concise bullet points. "
                    "Return only the bullet points, one per line, starting with '•'."
                ),
            },
            {"role": "user", "content": request.text},
        ],
    )

    summary = response.choices[0].message.content.strip()

    return {
        "input_length": len(request.text),
        "summary": summary,
    }


@app.get("/about")
def about():
    return {
        "project": "AI Document Assistant",
        "version": "1.0"
    }