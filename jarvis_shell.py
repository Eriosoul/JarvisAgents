import requests
import sys
import json
import os

# Colores para la terminal
class bcolors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def chat_with_jarvis():
    url = "http://localhost:8000/chat"
    session_id = "vsc_shell_session"
    
    os.system('cls' if os.name == 'nt' else 'clear')
    print(f"{bcolors.OKBLUE}{bcolors.BOLD}=== JARVIS INTERACTIVE SHELL ==={bcolors.ENDC}")
    print(f"{bcolors.OKCYAN}Escribe 'salir' para finalizar o 'clear' para limpiar la pantalla.{bcolors.ENDC}\n")
    
    while True:
        try:
            user_input = input(f"{bcolors.BOLD}Humano:{bcolors.ENDC} ")
            
            if user_input.lower() in ['salir', 'exit', 'quit']:
                print(f"{bcolors.WARNING}Jarvis: Hasta la vista, programador.{bcolors.ENDC}")
                break
            
            if user_input.lower() == 'clear':
                os.system('cls' if os.name == 'nt' else 'clear')
                print(f"{bcolors.OKBLUE}{bcolors.BOLD}=== JARVIS INTERACTIVE SHELL ==={bcolors.ENDC}\n")
                continue

            if not user_input.strip():
                continue

            payload = {
                "message": user_input,
                "session_id": session_id
            }
            
            print(f"{bcolors.OKGREEN}Jarvis:{bcolors.ENDC} ", end="", flush=True)
            
            # Usar stream=True para recibir la respuesta en tiempo real
            response = requests.post(url, json=payload, stream=True)
            
            if response.status_code == 200:
                for chunk in response.iter_lines():
                    if chunk:
                        decoded_chunk = chunk.decode('utf-8')
                        print(decoded_chunk, end="", flush=True)
                print("\n")
            else:
                print(f"\n{bcolors.FAIL}Error en el servidor: {response.status_code}{bcolors.ENDC}")
                
        except KeyboardInterrupt:
            print(f"\n{bcolors.WARNING}Interrupción detectada. Saliendo...{bcolors.ENDC}")
            break
        except Exception as e:
            print(f"\n{bcolors.FAIL}Error conectando con Jarvis: {str(e)}{bcolors.ENDC}")

if __name__ == "__main__":
    chat_with_jarvis()
