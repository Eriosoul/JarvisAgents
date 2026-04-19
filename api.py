from fastapi import FastAPI, HTTPException, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import pyttsx3
import os
import uuid
import shutil
from cerebro import cerebro

import json
from typing import List, Optional

app = FastAPI()

# Configuración de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

HISTORY_DIR = os.path.join(os.getcwd(), "history")
UPLOAD_DIR = os.path.join(os.getcwd(), "uploads")
os.makedirs(HISTORY_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    file_paths: Optional[List[str]] = None

def get_history_file(session_id: str):
    return os.path.join(HISTORY_DIR, f"{session_id}.json")

def load_history(session_id: str) -> List[dict]:
    path = get_history_file(session_id)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_history(session_id: str, history: List[dict]):
    path = get_history_file(session_id)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=4, ensure_ascii=False)

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        # Generar nombre único o usar el original
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        return {"filename": file.filename, "server_path": file_path}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
from fastapi.responses import FileResponse, StreamingResponse

@app.post("/chat")
async def chat(request: ChatRequest):
    session_id = request.session_id or str(uuid.uuid4())
    history = load_history(session_id)
    
    def event_generator():
        full_response = ""
        # Enviar el session_id como primer fragmento si es necesario
        # Para simplificar, el cliente lo recibirá en los headers o lo gestionará el mismo
        
        for chunk in cerebro.process_request(request.message, history, request.file_paths):
            full_response += chunk
            yield chunk
            
        # Guardar en el historial al terminar
        history.append({"role": "user", "content": request.message})
        history.append({"role": "assistant", "content": full_response})
        save_history(session_id, history)

    return StreamingResponse(event_generator(), media_type="text/plain", headers={"X-Session-Id": session_id})

@app.get("/history")
async def list_history():
    """Devuelve una lista de todas las sesiones con su título (primer mensaje)"""
    sessions = []
    for filename in os.listdir(HISTORY_DIR):
        if filename.endswith(".json"):
            session_id = filename.replace(".json", "")
            history = load_history(session_id)
            title = history[0]["content"][:30] + "..." if history else "Chat vacío"
            sessions.append({"id": session_id, "title": title})
    return sessions

@app.get("/history/{session_id}")
async def get_session_history(session_id: str):
    return load_history(session_id)

@app.delete("/history/{session_id}")
async def delete_session(session_id: str):
    path = get_history_file(session_id)
    if os.path.exists(path):
        os.remove(path)
        return {"status": "deleted"}
    raise HTTPException(status_code=404, detail="Sesión no encontrada")

@app.get("/voice")
async def get_voice(text: str, voice: str = "es-ES-AlvaroNeural"):
    try:
        filename = f"speech_{uuid.uuid4().hex}.mp3"
        filepath = os.path.join(os.getcwd(), "temp_audio", filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        engine = pyttsx3.init()
        engine.save_to_file(text, filepath)
        engine.runAndWait()
        
        return FileResponse(filepath, media_type="audio/mpeg", filename=filename)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
