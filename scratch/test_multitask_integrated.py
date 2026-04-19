import os
import sys
import time

# Añadir path para importaciones
sys.path.append(os.getcwd())

from cerebro import cerebro

def test_multitask_integration():
    print("=== TEST DE DESCOMPOSICION INTEGRADO ===\n")
    
    # El comando complejo que falló antes
    input_text = "Abre Visual Studio Code, busca una cancion en youtube y haz un pdf sobre Ion Creanga"
    
    print(f"Peticion: {input_text}")
    print("-" * 30)
    
    # Ejecutar a través de cerebro
    responses = list(cerebro.process_request(input_text))
    
    for r in responses:
        print(r, end="")
    
    print("\n" + "-" * 30)
    print("=== FIN DEL TEST ===")

if __name__ == "__main__":
    test_multitask_integration()
