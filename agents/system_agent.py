import os
import datetime
import shutil
from pathlib import Path

class SystemAgent:
    def __init__(self, model="phi3:mini"):
        self.name = "SystemAgent"
        self.model = model
        self.ollama_url = "http://localhost:11434/api/generate"

    def run(self, task):
        task_lower = task.lower()
        print(f"[SystemAgent] Interpretando tarea: {task}")

        # Intentar determinar el origen y destino inteligentemente
        origin = None
        destination = None
        
        if "descargas" in task_lower:
            origin = str(Path.home() / "Downloads")
        else:
            origin = os.getcwd()

        if any(word in task_lower for word in ["carpeta", "yaris", "jarvis", "bar", "media"]):
            destination = os.path.join(str(Path.home() / "Downloads"), "Jarvis_Media")
        
        # Si el usuario menciona "imágenes", definimos las extensiones
        extensions = (".png", ".jpg", ".jpeg", ".gif")
        
        try:
            # 1. Comandos directos de información y sistema
            if any(word in task_lower for word in ["hora", "fecha", "día"]):
                now = datetime.datetime.now()
                return f"Hoy es {now.strftime('%A, %d de %B de %Y')} y la hora es {now.strftime('%H:%M')}."
            
            if any(word in task_lower for word in ["lista", "archivos"]):
                files = os.listdir(".")
                return f"En la carpeta del proyecto tengo: {', '.join(files)}"

            if any(word in task_lower for word in ["abre", "lanza", "ejecuta"]) and any(word in task_lower for word in ["visual studio code", "vscode", "code", "vsc", "proyecto"]):
                import subprocess, re
                # Intentar extraer ruta
                path_match = re.search(r'[a-zA-Z]:\\[^\s?]+', task)
                path = path_match.group(0) if path_match else os.getcwd()
                
                try:
                    subprocess.Popen(["code", path], shell=True)
                    return f"Abrí Visual Studio Code en el proyecto: {path}. Ahora recordaré esta ubicación para futuras tareas de programación."
                except Exception as e:
                    return f"No he podido abrir VS Code: {str(e)}"

            # 2. Comandos de gestión de archivos (Organización Inteligente)
            if any(word in task_lower for word in ["organiza", "mueve", "gestiona", "limpiar", "carpeta", "archivos"]):
                # Categorías de organización
                cats = {
                    "Imagenes": [".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp"],
                    "Documentos": [".pdf", ".doc", ".docx", ".txt", ".xlsx", ".pptx", ".csv", ".epub"],
                    "Videos": [".mp4", ".mov", ".avi", ".mkv", ".flv", ".webm"],
                    "Audio": [".mp3", ".wav", ".wma", ".aac", ".flac"],
                    "Comprimidos": [".zip", ".rar", ".7z", ".tar", ".gz"],
                    "Instaladores": [".exe", ".msi", ".dmg", ".pkg"]
                }
                
                # Determinar carpeta de destino (nombre personalizado o por defecto)
                folder_name = "Jarvis_Media"
                if "carpeta que se llame" in task_lower or "carpeta llamada" in task_lower:
                    try:
                        # Buscamos el nombre entre comillas o la palabra después de "llamada"
                        if '"' in task:
                            folder_name = task.split('"')[1]
                        else:
                            parts = task_lower.split("llamada")
                            if len(parts) < 2: parts = task_lower.split("llame")
                            folder_name = parts[1].strip().split(" ")[0].capitalize()
                    except:
                        pass
                elif "organiza" in task_lower and not any(w in task_lower for word in ["media", "jarvis"]):
                    folder_name = "Descargas_Organizadas"

                base_destination = os.path.join(str(Path.home() / "Downloads"), folder_name)
                
                if not os.path.exists(base_destination):
                    os.makedirs(base_destination)

                stats = {cat: 0 for cat in cats}
                stats["Otros"] = 0
                total_moved = 0

                for file in os.listdir(origin):
                    full_path = os.path.join(origin, file)
                    
                    # Evitar procesar la propia carpeta de destino si está dentro del origen
                    if os.path.abspath(full_path) == os.path.abspath(base_destination):
                        continue
                        
                    if os.path.isfile(full_path):
                        ext = os.path.splitext(file)[1].lower()
                        target_cat = "Otros"
                        
                        for cat, extensions in cats.items():
                            if ext in extensions:
                                target_cat = cat
                                break
                        
                        # Crear subcarpeta de categoría
                        cat_dir = os.path.join(base_destination, target_cat)
                        if not os.path.exists(cat_dir):
                            os.makedirs(cat_dir)
                            
                        dest_path = os.path.join(cat_dir, file)
                        try:
                            if os.path.exists(dest_path):
                                os.remove(dest_path)
                            shutil.move(full_path, dest_path)
                            stats[target_cat] += 1
                            total_moved += 1
                        except Exception as move_err:
                            print(f"Error moviendo {file}: {move_err}")

                if total_moved > 0:
                    summary = ", ".join([f"{count} {cat}" for cat, count in stats.items() if count > 0])
                    return f"Hecho. He organizado '{origin}' en la carpeta '{folder_name}'. He movido {total_moved} archivos en total: {summary}."
                else:
                    return f"He revisado '{origin}' pero no he encontrado archivos nuevos para organizar en '{folder_name}'."
            
            return "Entendido, pero no estoy seguro de qué acción de sistema realizar exactamente."
                
        except Exception as e:
            return f"Hubo un error en la operación de sistema: {str(e)}"

system_agent = SystemAgent()
