import os
import uuid
import subprocess
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("tracks", exist_ok=True)

@app.get("/")
def home():
    return {"status": "Server is running"}

@app.get("/find-mp3")
def find_and_download(query: str):
    file_id = str(uuid.uuid4())
    output_template = f"tracks/{file_id}.%(ext)s"
    final_path = f"tracks/{file_id}.mp3"

    cmd = [
        "yt-dlp",
        "--cookies", "cookies.txt",
        f"ytsearch1:{query}",
        "-f", "bestaudio/best",
        "-x", "--audio-format", "mp3",
        "--audio-quality", "128K",
        "-o", output_template
    ]

    result = subprocess.run(cmd, capture_output=True, text=True, timeout=50)

    if result.returncode != 0 or not os.path.exists(final_path):
        print("YT-DLP ERROR:", result.stderr)
        raise HTTPException(status_code=500, detail=result.stderr[-300:])

    return FileResponse(final_path, media_type="audio/mpeg", filename=f"{query}.mp3")
