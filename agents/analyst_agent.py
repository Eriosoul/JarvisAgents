import os
import requests
import fitz  # PyMuPDF
import docx

class AnalystAgent:
    def __init__(self):
        self.name = "AnalystAgent"
        self.ollama_url = "http://localhost:11434/api/generate"

    def run(self, task, file_paths=None):
        """
        task: Descripción de lo que se quiere (resumen, comparación, etc)
        file_paths: Lista de rutas de archivos a analizar
        """
        print(f"[AnalystAgent] Analizando: {task} sobre {file_paths}")

        if not file_paths:
            return "AnalystAgent: No hay archivos seleccionados para analizar. Por favor, sube un documento primero."

        contents = []
        for path in file_paths:
            content = self.extract_text(path)
            if content:
                contents.append({
                    "name": os.path.basename(path),
                    "text": content
                })

        if not contents:
            return "AnalystAgent: No se pudo extraer texto de los archivos proporcionados."

        # Construir el prompt para Ollama
        prompt_content = "\n\n".join([f"--- DOCUMENTO: {c['name']} ---\n{c['text']}" for c in contents])
        
        # Limitar longitud si es necesario (Ollama context limit)
        if len(prompt_content) > 15000:
            prompt_content = prompt_content[:15000] + "\n\n...[Documento demasiado largo, recortado]..."

        final_prompt = f"""
        Actúa como un experto analista de documentos. 
        A continuación se presentan los contenidos de varios documentos:
        {prompt_content}

        TAREA DEL USUARIO: {task}

        Responde de forma clara, profesional y organizada. Si hay varios documentos, compáralos si el usuario lo pide.
        """

        try:
            res = requests.post(self.ollama_url, json={
                "model": getattr(self, 'model', 'gpt-oss:20b'), "prompt": final_prompt, "stream": False
            })
            return res.json()["response"]
        except Exception as e:
            return f"Error en el análisis: {str(e)}"

    def extract_text(self, path):
        if not os.path.exists(path):
            return ""

        ext = os.path.splitext(path)[1].lower()
        
        try:
            if ext == ".pdf":
                doc = fitz.open(path)
                text = ""
                for page in doc:
                    text += page.get_text()
                return text
            
            elif ext == ".docx":
                doc = docx.Document(path)
                return "\n".join([para.text for para in doc.paragraphs])
            
            elif ext in [".txt", ".md", ".py", ".js", ".html", ".css"]:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    return f.read()
            
            return ""
        except Exception as e:
            print(f"Error extrayendo texto de {path}: {str(e)}")
            return ""

analyst_agent = AnalystAgent()
