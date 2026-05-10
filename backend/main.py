from fastapi import FastAPI
from utils.logger import logger

app = FastAPI(
    title="AutoMind AI",
    version="1.0.0"
)

@app.get("/")
async def home():

    logger.info("AutoMind AI backend running")

    return {
        "status": "running",
        "project": "AutoMind AI"
    }