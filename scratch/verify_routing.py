import os
import sys

# Añadir el path actual
sys.path.append(os.getcwd())

from cerebro import cerebro

# Simular una petición
test_input = "Generame un pdf con puntos clave"
intent = cerebro.classify_intent(test_input)
print(f"Intento detectado para '{test_input}': {intent}")

if intent == "DOCUMENT":
    print("¡Éxito! Cerebro reconoce ahora la intención DOCUMENT.")
else:
    print(f"Fallo. Intento detectado: {intent}")
