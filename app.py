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

    # Попытка 1: YouTube через клиент Smart TV (работает без кук чаще других)
    cmd_yt = [
        "yt-dlp",
        f"ytsearch1:{query}",
        "--extractor-args", "youtube:player_client=tv_embedded,mediaconnect",
        "-f", "bestaudio/best",
        "-x", "--audio-format", "mp3",
        "--audio-quality", "128K",
        "-o", output_template
    ]
    subprocess.run(cmd_yt, capture_output=True, text=True, timeout=30)

    # Попытка 2: Если YouTube заблокировал дата-центр Render, качаем с SoundCloud без кук
    if not os.path.exists(final_path):
        cmd_sc = [
            "yt-dlp",
            f"scsearch1:{query}",
            "-f", "bestaudio/best",
            "-x", "--audio-format", "mp3",
            "--audio-quality", "128K",
            "-o", output_template
        ]
        result = subprocess.run(cmd_sc, capture_output=True, text=True, timeout=30)
        
        if result.returncode != 0 or not os.path.exists(final_path):
            print("ERROR:", result.stderr)
            raise HTTPException(status_code=500, detail="Не удалось скачать трек ни с YouTube, ни с SoundCloud")

    return FileResponse(final_path, media_type="audio/mpeg", filename=f"{query}.mp3")
