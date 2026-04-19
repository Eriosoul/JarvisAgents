import subprocess
import time
import sys
import os

print("""
=====================================================
         JARVIS AI - SISTEMA INICIADO
=====================================================
Se han mejorado los componentes:
1. Cerebro: Sistema de enrutamiento y sub-agentes.
2. Voz: Integración con Edge-TTS para voz realista.
3. UI: Interfaz Web con Next.js (El "Globo" móvil).

INSTRUCCIONES PARA EJECUTAR:
-----------------------------------------------------
1. En una terminal, ejecuta el BACKEND:
   cd d:\\pythonProject\\PrimerAgenteGemma
   python api.py

2. En OTRA terminal, ejecuta el FRONTEND:
   cd d:\\pythonProject\\PrimerAgenteGemma\\frontend
   npm run dev

3. Abre tu navegador en: http://localhost:3000
=====================================================
""")

# Preguntar si quiere iniciar el backend automáticamente
choice = input("¿Deseas iniciar el servidor backend (FastAPI) ahora mismo? (s/n): ")
if choice.lower() == 's':
    print("Iniciando FastAPI en localhost:8000...")
    subprocess.Popen([sys.executable, "api.py"])
    print("Backend iniciado en segundo plano.")
    print("Ahora recuerda ejecutar 'npm run dev' dentro de la carpeta 'frontend'.")
else:
    print("Entendido. Usa las instrucciones de arriba para iniciar manualmente.")