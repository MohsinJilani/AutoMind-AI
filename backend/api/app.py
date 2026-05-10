from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.ai_pipeline import AutoMindPipeline

app = FastAPI()

# CORS FIX
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

pipeline = AutoMindPipeline()


@app.get("/chat")
def chat(q: str):

    result = pipeline.run(q)

    return result