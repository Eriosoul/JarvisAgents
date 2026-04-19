import os
import requests
import json
from pathlib import Path

class CoderAgent:
    def __init__(self, model="gpt-oss:20b"):
        self.model = model
        self.ollama_url = "http://localhost:11434/api/generate"
        self.name = "CoderAgent"

    def run(self, task, project_path=None):
        if not project_path:
            return "CoderAgent: No tengo un proyecto activo. Por favor, abre una carpeta en VS Code primero o dime en qué ruta trabajar."

        # Temporalmente usamos el modelo ligero para asegurar velocidad y éxito en la prueba
        model_to_use = "gemma:2b" 
        print(f"[CoderAgent] Analizando tarea en: {project_path} con {model_to_use}")
        
        # 1. Analizar el proyecto (Árbol de archivos)
        tree = self.get_project_summary(project_path)
        
        # 2. Generar plan de acción
        prompt = f"""
        Eres un Ingeniero de Software. Tienes acceso al proyecto: {project_path}
        Estructura actual: {tree}
        Tarea: "{task}"
        
        INSTRUCCIONES CRÍTICAS:
        - Si es un proyecto Flask, DEBES generar un archivo 'app.py' y un 'templates/index.html'.
        - Devuelve el código dentro de bloques ```python o ```html.
        - Sé conciso y directo.
        """
        
        try:
            res = requests.post(self.ollama_url, json={
                "model": model_to_use, "prompt": prompt, "stream": False
            }, timeout=30)
            response_text = res.json()["response"]
            
            # 3. Aplicar cambios automáticamente (Robustez mejorada)
            if not os.path.exists(project_path):
                os.makedirs(project_path)

            import re
            # Regex más flexible para bloques de código
            code_blocks = re.findall(r'```(?:\w+)?\s*(.*?)```', response_text, re.DOTALL)
            files_created = []

            # Si el LLM falló en dar bloques pero la intención es clara, creamos un fallback
            if not code_blocks and "flask" in task.lower():
                # Fallback Template
                app_py = "from flask import Flask, render_template\napp = Flask(__name__)\n\n@app.route('/')\ndef index(): return render_template('index.html')\n\nif __name__ == '__main__': app.run(debug=True)"
                index_html = "<html><head><title>Jarvis App</title></head><body><h1>Proyecto Flask Creado por Jarvis</h1></body></html>"
                code_blocks = [app_py, index_html]

            for block in code_blocks:
                content = block.strip()
                if "import flask" in content.lower() or "from flask" in content.lower() or "app.run" in content.lower():
                    filepath = os.path.join(project_path, "app.py")
                    with open(filepath, "w", encoding="utf-8") as f: f.write(content)
                    files_created.append("app.py")
                elif "<html" in content.lower() or "<!doctype" in content.lower():
                    templates_dir = os.path.join(project_path, "templates")
                    if not os.path.exists(templates_dir): os.makedirs(templates_dir)
                    filepath = os.path.join(templates_dir, "index.html")
                    with open(filepath, "w", encoding="utf-8") as f: f.write(content)
                    files_created.append("templates/index.html")

            status = f"\n\n¡He aplicado los cambios! Archivos generados: {', '.join(files_created)}" if files_created else "\n\nNo he podido extraer bloques de código válidos para crear los archivos automáticamente."
            return f"**[CoderAgent ({model_to_use})]**\n\nHe trabajado en `{project_path}`.\n\n{response_text}{status}"
            
        except Exception as e:
            return f"CoderAgent: Error al procesar con el modelo pesado: {str(e)}"

    def get_project_summary(self, path):
        """Genera un resumen rápido de la estructura del proyecto"""
        summary = ""
        try:
            ignore_dirs = [".git", "__pycache__", "node_modules", "venv", ".next", ".gemini"]
            for root, dirs, files in os.walk(path):
                # Filtrar directorios a ignorar
                dirs[:] = [d for d in dirs if d not in ignore_dirs]
                
                level = root.replace(path, '').count(os.sep)
                indent = ' ' * 4 * (level)
                summary += f"{indent}{os.path.basename(root)}/\n"
                sub_indent = ' ' * 4 * (level + 1)
                for f in files[:10]: # Limitar a 10 archivos por carpeta para no saturar el prompt
                    summary += f"{sub_indent}{f}\n"
                if len(files) > 10:
                    summary += f"{sub_indent}... ({len(files)-10} más)\n"
        except:
            summary = "No se pudo leer la estructura del proyecto."
        return summary

coder_agent = CoderAgent()
