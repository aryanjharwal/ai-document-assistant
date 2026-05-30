from fastapi import FastAPI

app = FastAPI(title="AI Document Assistant")


@app.get("/")
def root():
    return {"message": "Hello World",
           "owner": "Aryan",
           "status": "Building MVP"}