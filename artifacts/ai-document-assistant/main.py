from fastapi import FastAPI, UploadFile, File, HTTPException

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

    return {
        "filename": file.filename,
        "file_size_bytes": len(contents),
    }
@app.get("/about")
def about():
    return {
        "project": "AI Document Assistant",
        "version": "1.0"
    }