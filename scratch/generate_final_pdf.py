import os
import sys

# Añadir el path actual para importar el agente
sys.path.append(os.getcwd())

from agents.document_agent import document_agent

points = [
    {"nombre": "Importación", "valor": "Procesamiento automático de datos"},
    {"nombre": "Análisis", "valor": "Generación de informes y análisis de datos"},
    {"nombre": "Soporte", "valor": "Servicio al cliente rápido y eficiente"},
    {"nombre": "Integración", "valor": "Integración con diferentes sistemas y aplicaciones"},
    {"nombre": "Escalabilidad", "valor": "Capacidad de respuesta rápida a las cargas y escalabilidad para manejar grandes conjuntos de datos"}
]

result = document_agent.generate_key_points_pdf("Puntos Clave del Sistema", points, filename="points_clave_final.pdf")
print(result)
