from fastapi import FastAPI, UploadFile, File, HTTPException
from pypdf import PdfReader
import io

app = FastAPI(title="AI Document Assistant")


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

    return {
        "filename": file.filename,
        "num_pages": num_pages,
        "text_preview": extracted_text[:500],
    }
@app.get("/about")
def about():
    return {
        "project": "AI Document Assistant",
        "version": "1.0"
    }