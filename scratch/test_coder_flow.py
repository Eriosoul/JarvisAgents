import os
import sys

# Añadir path
sys.path.append(os.getcwd())

from cerebro import cerebro

def test_full_coder_flow():
    print("=== TEST FLOW CODER AGENT ===\n")
    
    # 1. Simular apertura de proyecto
    print("[STEP 1] Abriendo proyecto...")
    pet_open = "Abre visual studio code en el proyecto D:\\Videos"
    responses = list(cerebro.process_request(pet_open))
    for r in responses: print(r, end="")
    print(f"\nPath registrado en Cerebro: {cerebro.active_project_path}\n")
    
    # 2. Simular tarea compleja de programación
    print("[STEP 2] Pidiendo tarea compleja...")
    pet_code = "Implementa un sistema de autenticacion avanzado con JWT en este proyecto"
    responses = list(cerebro.process_request(pet_code))
    for r in responses: print(r, end="")
    print("\n\n=== FIN TEST FLOW ===")

if __name__ == "__main__":
    test_full_coder_flow()
