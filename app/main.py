from fastapi import FastAPI
from pydantic import BaseModel
from transformers import pipeline
import time

app = FastAPI()

# Load model once at startup (VERY IMPORTANT)
model = pipeline(
    "text2text-generation",
    model="google/flan-t5-small"
)

class Request(BaseModel):
    prompt: str

@app.post("/generate")
def generate(req: Request):
    start = time.time()

    result = model(req.prompt, max_new_tokens=50)

    latency = round((time.time() - start) * 1000, 2)

    return {
        "response": result[0]["generated_text"],
        "latency_ms": latency
    }

@app.get("/health")
def health():
    return {"status": "ok"}