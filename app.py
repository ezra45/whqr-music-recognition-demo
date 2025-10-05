from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import Annotated
import tempfile
import os
import asyncio

from shazamio import Shazam
from pydub import AudioSegment

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

CHUNK_MS = 120 * 1000  

async def process_audio(path: str):
    audio = AudioSegment.from_file(path)
    shazam = Shazam()

    tasks = []
    for i in range(0, len(audio), CHUNK_MS):
        chunk = audio[i:i+CHUNK_MS]
        # Save chunk to temp WAV
        chunk_path = f"{path}_{i}.wav"
        chunk.export(chunk_path, format="wav")
        tasks.append(shazam.recognize(chunk_path))

    results = await asyncio.gather(*tasks)

    # Deduplicate by track ID/title
    seen = set()
    unique = []
    for res in results:
        if res and "track" in res:
            tid = res["track"]["key"]
            if tid not in seen:
                seen.add(tid)
                unique.append({
                    "title": res["track"]["title"],
                    "subtitle": res["track"]["subtitle"],
                    "url": res["track"].get("url"),
                    
                })

    return unique


@app.post("/identify")
async def identify(file: Annotated[UploadFile, File(...)]):
    if not file.content_type.startswith("audio/"):
        raise HTTPException(415, detail="Only audio files are supported")

    # Save upload to temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
        path = tmp.name
        content = await file.read()
        tmp.write(content)

    try:
        result = await process_audio(path)
        return JSONResponse({"filename": file.filename, "results": result})
    finally:
        if os.path.exists(path):
            os.unlink(path)
