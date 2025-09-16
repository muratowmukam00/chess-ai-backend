from fastapi import FastAPI

app = FastAPI(title="Chess AI Backend", version="0.1.0")


@app.get("/")
async def root():
    return {"message": "Hello Chess AI!"}
