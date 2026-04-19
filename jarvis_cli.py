import requests
import sys
import json

def chat_with_jarvis(message):
    url = "http://localhost:8000/chat"
    payload = {
        "message": message,
        "session_id": "cli_session"
    }
    
    print("-" * 50)
    print(f"Enviando a Jarvis: {message}")
    print("-" * 50)
    
    try:
        # Usar stream=True para recibir la respuesta en tiempo real
        response = requests.post(url, json=payload, stream=True)
        
        if response.status_code == 200:
            for chunk in response.iter_lines():
                if chunk:
                    decoded_chunk = chunk.decode('utf-8')
                    print(decoded_chunk, end="", flush=True)
            print("\n")
        else:
            print(f"\nError en el servidor: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"\nError conectando con Jarvis: {str(e)}")
        print("Asegurate de que 'api.py' este corriendo en http://localhost:8000")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python jarvis_cli.py \"Tu mensaje aqui\"")
    else:
        user_msg = " ".join(sys.argv[1:])
        chat_with_jarvis(user_msg)
