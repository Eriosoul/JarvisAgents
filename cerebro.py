import requests
from agents.system_agent import system_agent
from agents.web_agent import web_agent
from agents.developer_agent import developer_agent
from agents.executor_agent import executor_agent
from agents.analyst_agent import analyst_agent
from agents.document_agent import document_agent
from agents.coder_agent import coder_agent

class Cerebro:
    def __init__(self, light_model="gemma:2b", heavy_model="gpt-oss:20b"):
        self.light_model = light_model
        self.heavy_model = heavy_model
        self.ollama_url = "http://localhost:11434/api/generate"
        self.active_project_path = None # Seguimiento del proyecto en VS Code 
        
        # Injectar modelos en los agentes
        developer_agent.model = self.heavy_model
        analyst_agent.model = self.heavy_model
        coder_agent.model = self.heavy_model # El Coder usa siempre el pesado
        system_agent.model = self.light_model

    def classify_intent(self, task, has_files=False):
        """Detección rápida por palabras clave + LLM LIGERO como fallback"""
        # Limpiar formato de lista si viene de descomposición
        task_lower = task.lower().strip()
        if task_lower.startswith("- "): task_lower = task_lower[2:]
        if task_lower.startswith("* "): task_lower = task_lower[2:]
        import re
        task_lower = re.sub(r'^\d+[\.\)]\s*', '', task_lower)
        
        # Atajos instantáneos
        if any(w in task_lower for w in ["implementa", "refactoriza", "sistema", "arquitectura", "backend", "frontend", "api", "flask"]):
            return "CODER"
        if any(w in task_lower for w in ["codigo", "programar", "desarrolla", "clase", "funcion", "archivo", "fichero"]):
            return "DEVELOPER"
        if any(word in task_lower for word in ["abre", "lanza", "ejecuta"]) and any(word in task_lower for word in ["visual studio code", "vscode", "code", "vsc", "proyecto"]):
            return "SYSTEM"
        if "abre" in task_lower and "proyecto" in task_lower:
            return "SYSTEM"
        if any(w in task_lower for w in ["hora", "fecha", "lista archivos", "organiza", "carpeta"]):
            return "SYSTEM"
        if any(w in task_lower for w in ["busca", "google", "youtube", "quien es", "clima"]):
            return "WEB"
        if any(w in task_lower for w in ["analiza", "resume", "lee el documento"]) or has_files:
            return "ANALYST"
        if any(w in task_lower for w in ["pdf", "documento", "informe", "generar pdf"]):
            return "DOCUMENT"
            
        prompt = f"Clasifica el mensaje en una sola palabra (SYSTEM, WEB, DEVELOPER, CODER, ANALYST, CHAT): \"{task}\""
        try:
            res = requests.post(self.ollama_url, json={
                "model": self.light_model, "prompt": prompt, "stream": False
            })
            intent = res.json()["response"].strip().upper()
            for possible in ["SYSTEM", "WEB", "DEVELOPER", "CODER", "EXECUTOR", "ANALYST", "DOCUMENT", "CHAT"]:
                if possible in intent: return possible
            return "CHAT"
        except:
            return "CHAT"

    def normalize_text(self, text):
        import unicodedata
        prefixes = ["jarvis,", "jarvis", "oye jarvis", "escucha jarvis", "ahora si", "por favor"]
        text_lower = text.lower()
        for p in prefixes:
            if text_lower.startswith(p):
                text = text[len(p):].strip()
                if text.startswith(",") or text.startswith("."):
                    text = text[1:].strip()
                break
        
        nfkd_form = unicodedata.normalize('NFKD', text)
        return "".join([c for c in nfkd_form if not unicodedata.combining(c)])

    def decompose_tasks(self, user_input):
        """Usa el LLM para dividir una frase compleja en tareas simples"""
        if len(user_input) < 15 or not any(c in user_input for c in [",", " y ", " e ", " ademas"]):
            return [user_input]
            
        prompt = f"""
        Divide la siguiente peticion del usuario en una lista de tareas independientes y concisas.
        Devuelve SOLO las tareas, una por linea, sin numeros ni explicaciones.
        
        Peticion: "{user_input}"
        
        Tareas:
        """
        try:
            res = requests.post(self.ollama_url, json={
                "model": self.light_model, "prompt": prompt, "stream": False
            })
            tasks = res.json()["response"].strip().split("\n")
            return [t.strip() for t in tasks if t.strip()]
        except:
            return [user_input]

    def process_request(self, user_input, history=None, file_paths=None):
        print(f"[Cerebro] Procesando: {user_input}")
        
        # Descomponer tareas si es necesario
        tasks = self.decompose_tasks(user_input)
        if len(tasks) > 1:
            print(f"[Cerebro] Tareas detectadas: {tasks}")
            yield f"He detectado {len(tasks)} tareas. Procedo a realizarlas una por una:\n\n"
        
        # Pre-escaneo de rutas para sincronizar contexto antes de empezar
        for sub in tasks:
            import re
            # Regex más robusta para rutas de Windows (incluyendo letras de unidad y espacios controlados)
            path_match = re.search(r'([a-zA-Z]:\\[^,;"]*)', sub)
            if path_match:
                # Limpiar el path de palabras comunes al final (como "llamado", "con", etc.)
                potential_path = path_match.group(1).strip()
                for stop in [" llamado", " con ", " para ", " y "]:
                    if stop in potential_path:
                        potential_path = potential_path.split(stop)[0]
                
                self.active_project_path = potential_path.strip()
                print(f"[Cerebro] Contexto pre-escaneado (ROBUSTO): {self.active_project_path}")
                break

        for i, sub_task in enumerate(tasks, 1):
            if len(tasks) > 1:
                yield f"**Tarea {i}:** {sub_task}\n"
            
            clean_task = self.normalize_text(sub_task)
            intent = self.classify_intent(clean_task, has_files=(file_paths is not None and len(file_paths) > 0))
            print(f"[Cerebro] Sub-tarea: {clean_task} | Intención: {intent}")

            if intent == "SYSTEM":
                res = system_agent.run(clean_task)
                # Sincronizar contexto de proyecto si el SystemAgent lo detectó
                if "proyecto:" in res:
                    import re
                    path_match = re.search(r'[a-zA-Z]:\\[^\s?]+', res)
                    if path_match:
                        self.active_project_path = path_match.group(0)
                        print(f"[Cerebro] Contexto de proyecto actualizado a: {self.active_project_path}")
                yield res
            elif intent == "WEB":
                yield web_agent.run(clean_task)
            elif intent == "DEVELOPER":
                yield developer_agent.run(clean_task)
            elif intent == "EXECUTOR":
                yield executor_agent.run(clean_task)
            elif intent == "ANALYST":
                yield analyst_agent.run(clean_task, file_paths)
            elif intent == "DOCUMENT":
                yield document_agent.run(clean_task)
            elif intent == "CODER":
                # Pasar el path del proyecto activo al CoderAgent
                yield coder_agent.run(clean_task, project_path=self.active_project_path)
            else:
                for chunk in self.call_ollama(clean_task, history):
                    yield chunk
            
            if len(tasks) > 1:
                yield "\n\n"

    def call_ollama(self, prompt, history=None, system_prompt="Eres Jarvis, un asistente IA avanzado. Sarcástico pero servicial. IMPORTANTE: Usa SIEMPRE bloques de código de Markdown."):
        full_prompt = f"System: {system_prompt}\n"
        if history:
            for h in history[-5:]:
                role = "Usuario" if h["role"] == "user" else "Jarvis"
                full_prompt += f"{role}: {h['content']}\n"
        
        full_prompt += f"Usuario: {prompt}\nJarvis:"
        
        try:
            import json
            response = requests.post(
                self.ollama_url,
                json={"model": self.light_model, "prompt": full_prompt, "stream": True},
                stream=True
            )
            for line in response.iter_lines():
                if line:
                    chunk = json.loads(line)
                    if "response" in chunk:
                        yield chunk["response"]
        except Exception as e:
            yield f"Error conectando con Ollama: {str(e)}"

cerebro = Cerebro()
