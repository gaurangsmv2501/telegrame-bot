from fastapi import FastAPI
app = FastAPI(title="Education Quiz Pro API", version="0.2.0")

@app.get("/health")
async def health():
    return {"status": "ok", "app": "Education Quiz Pro"}
