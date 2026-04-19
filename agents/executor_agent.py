import subprocess
import os
import shlex

class ExecutorAgent:
    def __init__(self):
        self.name = "ExecutorAgent"

    def run(self, task):
        task_lower = task.lower()
        print(f"[ExecutorAgent] Ejecutando: {task}")

        # Lógica para abrir aplicaciones específicas
        if "abre" in task_lower or "abrir" in task_lower:
            target_path = "."
            
            # 1. Buscar rutas absolutas (D:\..., C:\...)
            import re
            path_match = re.search(r'[a-zA-Z]:\\[^ ]*', task)
            if path_match:
                target_path = path_match.group(0).rstrip(".,;")
            else:
                # 2. Buscar si mencionó una carpeta en ubicaciones comunes
                words = task.replace(",", "").replace(".", "").split()
                from pathlib import Path
                workspace = str(Path.home() / "Jarvis_Workspace")
                
                for word in words:
                    if word.lower() in ["code", "visual", "studio", "pycharm", "con", "el", "la", "abre", "abrir"]:
                        continue
                    
                    potential_paths = [
                        os.path.join(workspace, word),
                        os.path.join("D:\\", word),
                        word
                    ]
                    for p in potential_paths:
                        if os.path.exists(p) and os.path.isdir(p):
                            target_path = p
                            break
                    if target_path != ".": break

            if "visual" in task_lower or "code" in task_lower:
                return self.open_app("code", target_path)
            if "pycharm" in task_lower:
                return self.open_app("pycharm", target_path)
            if "terminal" in task_lower or "consola" in task_lower:
                os.system("start cmd")
                return "Consola abierta sir."
            if "calculadora" in task_lower:
                os.system("start calc")
                return "Calculadora a su servicio."

        # Ejecución de comandos genéricos
        return self.execute_shell(task)

    def open_app(self, app, path="."):
        try:
            # Resolución de ruta absoluta para el mensaje
            abs_path = os.path.abspath(path)
            subprocess.Popen([app, path], shell=True)
            return f"Hecho sir. Abriendo {app} en la ubicación: {abs_path}"
        except Exception as e:
            return f"Error al intentar abrir {app}: {str(e)}"

    def execute_shell(self, command):
        """Ejecuta un comando directamente en la terminal de Windows"""
        try:
            # Limpiamos el comando si Jarvis lo decoró con texto
            # (Aunque el Cerebro nuevo debería pasar solo el comando)
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=15)
            
            output = result.stdout if result.stdout else ""
            error = result.stderr if result.stderr else ""
            
            if result.returncode == 0:
                return f"Comando ejecutado con éxito:\n{output}"
            else:
                return f"El comando falló (Código {result.returncode}):\n{error}"
        except Exception as e:
            return f"Error crítico ejecutando el comando: {str(e)}"

executor_agent = ExecutorAgent()
