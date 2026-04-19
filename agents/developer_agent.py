import os
import shutil
from pathlib import Path
from agents.web_agent import web_agent
import requests
import re

class DeveloperAgent:
    def __init__(self, workspace=None):
        self.workspace = workspace or str(Path.home() / "Jarvis_Workspace")
        if not os.path.exists(self.workspace):
            os.makedirs(self.workspace)
        self.ollama_url = "http://localhost:11434/api/generate"
        print(f"[DeveloperAgent] Workspace configurado en: {self.workspace}")

    def run(self, task):
        task_lower = task.lower()
        
        # Detección de ruta (prioridad) - Captura la ruta completa hasta el final de la cadena o un espacio
        drive_match = re.search(r'[a-zA-Z]:\\[^\s]+', task)
        
        # Contexto: "en ese proyecto" o "en el proyecto"
        # Por ahora lo hardcodeamos a la última ubicación conocida si el usuario lo pide
        last_project = "D:\\MiNuevaAppPorJarvis" 
        
        target_base = self.workspace
        if drive_match:
            target_base = drive_match.group(0)
        elif "en ese proyecto" in task_lower or "en el proyecto" in task_lower:
            target_base = last_project

        # 1. GENERAR UN ARCHIVO (Mayor especificidad)
        if any(word in task_lower for word in ["archivo", "fichero", "genera un .", "crea un ."]):
            return self.create_file_from_task(task, target_base)

        # 2. IMPLEMENTAR FUNCIONALIDAD (CRUD, etc)
        if any(word in task_lower for word in ["crud", "añade", "implementa", "funcionalidad", "agrega"]):
            # Si no hay ruta en el mensaje, usamos el proyecto actual
            project_path = target_base if drive_match or target_base == last_project else os.path.join(self.workspace, "MiNuevaAppPorJarvis")
            return self.implement_feature(task, project_path)

        # 3. CREAR UN NUEVO PROYECTO (Boilerplate)
        if any(word in task_lower for word in ["proyecto", "app", "inicializa", "crea una app"]) or \
           ( "nuevo" in task_lower and "archivo" not in task_lower ):
            return self.create_boilerplate(task)

        return "DeveloperAgent: Tarea no reconocida. Puedo crear proyectos, archivos o implementar funcionalidades."

    def implement_feature(self, description, project_path):
        """Usa el LLM para generar código real e integrarlo en el proyecto"""
        print(f"[DeveloperAgent] Implementando feature: {description} en {project_path}")
        
        if not os.path.exists(project_path):
            return f"No encontré el proyecto en {project_path}. Por favor, dime dónde está."

        # Prompt para generar el CRUD
        prompt = f"""
        Eres un programador experto en FastAPI. 
        Genera el código Python completo para implementar un '{description}' en una aplicación FastAPI.
        Usa SQLite para la persistencia.
        Incluye modelos de SQLAlchemy, esquemas de Pydantic y los endpoints CRUD.
        Devuelve SOLO el código Python necesario, sin explicaciones, listo para ser insertado en main.py.
        """
        
        try:
            res = requests.post(self.ollama_url, json={
                "model": getattr(self, 'model', 'gpt-oss:20b'), "prompt": prompt, "stream": False
            })
            generated_code = res.json()["response"]
            # Limpiar posibles bloques markdown del LLM
            generated_code = generated_code.replace("```python", "").replace("```", "").strip()

            # Guardar el código en main.py (sobrescribiendo o añadiendo)
            main_path = os.path.join(project_path, "main.py")
            with open(main_path, "w", encoding="utf-8") as f:
                f.write(generated_code)
            
            return f"¡Hecho! He implementado el {description} en {main_path}. He configurado SQLite y los endpoints correspondientes."
        except Exception as e:
            return f"DeveloperAgent: Error generando el código: {str(e)}"

    def create_boilerplate(self, task):
        # 1. Intentar extraer nombre del proyecto
        project_name = "Jarvis_Project_New"
        if "llamado" in task:
            project_name = task.split("llamado")[1].strip().split(" ")[0].replace('"', '').replace("'", "")
        elif "app" in task.lower():
            # Intentar buscar la palabra después de "app" o "proyecto"
            parts = task.split()
            for i, word in enumerate(parts):
                if word.lower() in ["app", "proyecto"] and i + 1 < len(parts):
                    project_name = parts[i+1].replace('"', '').replace("'", "")
                    break

        # 2. Detección de ruta personalizada (Ej: D:\ o C:\)
        custom_base = self.workspace
        drive_match = re.search(r'[a-zA-Z]:\\', task)
        if drive_match:
            custom_base = drive_match.group(0)
        
        project_path = os.path.join(custom_base, project_name)
        
        try:
            if os.path.exists(project_path):
                return f"El proyecto '{project_name}' ya existe en {custom_base}."
            
            os.makedirs(project_path)
            
            # Crear una estructura básica (FastAPI por defecto para este ejemplo)
            with open(os.path.join(project_path, "main.py"), "w", encoding="utf-8") as f:
                f.write("from fastapi import FastAPI\n\napp = FastAPI()\n\n@app.get('/')\ndef read_root():\n    return {'Hello': 'Jarvis'}\n")
            
            with open(os.path.join(project_path, "requirements.txt"), "w", encoding="utf-8") as f:
                f.write("fastapi\nuvicorn\n")

            return f"He creado la estructura de tu nueva app '{project_name}' en {project_path}. ¡Listo para programar!"
        except Exception as e:
            return f"Error creando el proyecto: {str(e)}"

    def create_file_from_task(self, task, target_base=None):
        # Lógica mejorada para crear un archivo
        try:
            # 1. Intentar extraer el nombre del archivo
            filename = "temp_file.txt"
            words = task.split()
            
            # Buscar palabras con extensiones comunes o después de "llamado"
            if "llamado" in task:
                filename = task.split("llamado")[1].strip().split(" ")[0].replace('"', '').replace("'", "")
            else:
                for word in reversed(words):
                    if "." in word and len(word) > 2:
                        filename = word.replace('"', '').replace("'", "").replace(",", "").replace(".", "", 1 if word.startswith(".") else 0)
                        # Re-verificar extensión
                        if "." not in filename: filename += ".py"
                        break
            
            base = target_base or self.workspace
            # Asegurar que el path es absoluto y correcto para Windows
            if base and not os.path.isabs(base):
                base = os.path.abspath(os.path.join(os.getcwd(), base))
            
            path = os.path.join(base, filename)
            
            # Asegurar que el directorio base existe (especialmente para unidades externas)
            if not os.path.exists(base):
                try:
                    os.makedirs(base)
                except:
                    # Si falla makedirs, intentar crear la carpeta de nivel superior si es necesario
                    parent = os.path.dirname(base)
                    if not os.path.exists(parent): os.makedirs(parent)
                    os.makedirs(base)

            with open(path, "w", encoding="utf-8") as f:
                f.write(f"# Archivo '{filename}' creado por Jarvis DeveloperAgent\n")
                f.write("# Listo para codificar.\n")
            
            return f"He creado el archivo '{filename}' en la ubicación: {os.path.abspath(path)}."
        except Exception as e:
            return f"Error al crear archivo: {str(e)}"

developer_agent = DeveloperAgent()
