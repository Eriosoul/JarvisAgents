import os
import sys
import time

# Añadir path para importaciones
sys.path.append(os.getcwd())

from agents.web_agent import web_agent
from agents.system_agent import system_agent
from agents.developer_agent import developer_agent
from agents.document_agent import document_agent

def run_tests():
    print("=== INICIANDO TEST DE AGENTES JARVIS ===\n")

    # 1. TEST WebAgent (YouTube)
    print("[TEST 1] WebAgent: Reproduciendo canción en YouTube...")
    res1 = web_agent.run("ponme una cancion de Ion Creanga")
    print(f"Resultado: {res1}\n")
    time.sleep(2)

    # 2. TEST SystemAgent (VS Code)
    print("[TEST 2] SystemAgent: Abriendo Visual Studio Code...")
    res2 = system_agent.run("abre visual studio code")
    print(f"Resultado: {res2}\n")
    time.sleep(1)

    # 3. TEST DeveloperAgent (HTML en D:\Videos)
    print("[TEST 3] DeveloperAgent: Generando HTML en D:\\Videos...")
    # Asegurar que el directorio existe (usando python para evitar fallos de shell)
    target_dir = "D:\\Videos"
    if not os.path.exists(target_dir):
        try:
            os.makedirs(target_dir)
            print(f"Creado directorio: {target_dir}")
        except:
            print(f"No se pudo crear {target_dir}, usando workspace local.")
            target_dir = os.path.join(os.getcwd(), "test_videos")
            os.makedirs(target_dir, exist_ok=True)
    
    res3 = developer_agent.run(f"genera un archivo llamado prueba.html en {target_dir}")
    print(f"Resultado: {res3}\n")
    time.sleep(1)

    # 4. TEST DocumentAgent (Ion Creanga PDF)
    print("[TEST 4] DocumentAgent: Generando PDF sobre Ion Creanga...")
    info_creanga = [
        {"nombre": "Origen", "valor": "Nacio en Humulesti en 1837, en una familia de campesinos."},
        {"nombre": "Legado", "valor": "Es el pilar de la prosa rumana, famoso por 'Recuerdos de la infancia'."},
        {"nombre": "Estilo", "valor": "Uso magistral del humor, el lenguaje coloquial y el folklore rural."},
        {"nombre": "Carrera", "valor": "Fue diacono y maestro antes de dedicarse plenamente a la literatura."},
        {"nombre": "Obras", "valor": "Ademas de sus memorias, escribio cuentos clasicos como 'La cabra y los tres cabritos'."}
    ]
    res4 = document_agent.generate_key_points_pdf("Ion Creanga: El Narrador de Humulesti", info_creanga, filename="Ion_Creanga_Bio.pdf")
    print(f"Resultado: {res4}\n")

    print("=== TESTS COMPLETADOS ===")

if __name__ == "__main__":
    run_tests()
