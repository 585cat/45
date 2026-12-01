import os
import uuid
import subprocess
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Разрешаем запросы с любого вашего сайта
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
        f"ytsearch1:{query}",
        "-x", "--audio-format", "mp3",
        "--audio-quality", "128K",
        "-o", output_template
    ]

    try:
        subprocess.run(cmd, check=True, timeout=45)
        if not os.path.exists(final_path):
            raise HTTPException(status_code=404, detail="Файл не создан")
        
        return FileResponse(final_path, media_type="audio/mpeg", filename=f"{query}.mp3")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
