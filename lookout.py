import time
import requests
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Configuración
WATCH_FILE = "instrucciones.jarvis"
API_URL = "http://localhost:8000/chat"
SESSION_ID = "lookout_session"

class JarvisHandler(FileSystemEventHandler):
    def on_modified(self, event):
        if not event.is_directory and os.path.basename(event.src_path) == WATCH_FILE:
            self.process_instructions()

    def process_instructions(self):
        try:
            with open(WATCH_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
            
            if not content or content.startswith("[PROCESADO]") or content.startswith("[EN PROGRESO]"):
                return

            print(f"\n[Lookout] Nueva instrucción detectada: {content[:50]}...")
            
            # Marcar como en progreso
            with open(WATCH_FILE, "w", encoding="utf-8") as f:
                f.write(f"[EN PROGRESO] {content}")

            payload = {
                "message": content,
                "session_id": SESSION_ID
            }
            
            response = requests.post(API_URL, json=payload, stream=True)
            
            full_response = ""
            if response.status_code == 200:
                for chunk in response.iter_lines():
                    if chunk:
                        full_response += chunk.decode('utf-8')
            
            # Marcar como completado y guardar respuesta
            with open(WATCH_FILE, "w", encoding="utf-8") as f:
                f.write(f"[PROCESADO] {content}\n\nRespuesta de Jarvis:\n{full_response}")
            
            print("[Lookout] Tarea completada con éxito.")

        except Exception as e:
            print(f"[Lookout] Error: {str(e)}")

def start_lookout():
    # Crear el archivo si no existe
    if not os.path.exists(WATCH_FILE):
        with open(WATCH_FILE, "w", encoding="utf-8") as f:
            f.write("# Escribe aquí lo que quieres que Jarvis haga y guarda el archivo.\n")

    event_handler = JarvisHandler()
    observer = Observer()
    observer.schedule(event_handler, path=".", recursive=False)
    observer.start()
    
    print(f"=== MODO LOOKOUT ACTIVADO ===")
    print(f"Vigilando el archivo: {WATCH_FILE}")
    print("Simplemente escribe una instrucción y guarda el archivo para que Jarvis actúe.")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

if __name__ == "__main__":
    start_lookout()
