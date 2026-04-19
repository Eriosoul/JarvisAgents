import os
import sys

# Añadir path
sys.path.append(os.getcwd())

from cerebro import cerebro

def debug_full_request():
    print("=== DEBUG FULL REQUEST ===\n")
    user_input = "Crea un mini proyecto en E:\JarvisApp con una web sencilla en HTML y un backend en Python con Flask. Abre el proyecto en Visual Studio Code."
    
    print(f"Peticion: {user_input}")
    print("-" * 30)
    
    responses = list(cerebro.process_request(user_input))
    
    for r in responses:
        print(f"RESPONSE CHUNK: {r}\n")
    
    print("-" * 30)
    print(f"Active project path after run: {cerebro.active_project_path}")

if __name__ == "__main__":
    debug_full_request()
