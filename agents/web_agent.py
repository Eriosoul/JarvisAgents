import webbrowser
from youtubesearchpython import VideosSearch

class WebAgent:
    def __init__(self):
        self.name = "WebAgent"
        self.sites = {
            "google": "https://www.google.com",
            "youtube": "https://www.youtube.com",
            "github": "https://www.github.com",
            "chatgpt": "https://chat.openai.com",
        }

    def run(self, task):
        task = task.lower()
        
        # Caso especial: YouTube / Reproducir / Búsqueda General
        if any(w in task for w in ["youtube", "ponme", "pon ", "reproduc", "reprodiu", "repro", "busca", "qué es", "quién es", "quien es", "que es", "dime sobre", "información", "canción", "cancion", "música", "musica"]):
            # Limpiar la consulta
            query = task
            # Lista extensa de palabras a limpiar para dejar solo el término de búsqueda
            stopwords = [
                "busca", "reproduce", "reproducir", "reprodiu", "repro", "ponme", "pon ", "pone", 
                "qué es", "quién es", "quien es", "que es", "dime sobre", 
                "información", "en youtube", "el video de", "la canción de", 
                "la cancion de", "canción", "cancion", "música", "musica", "alguna de",
                "una cancion de", "una musica de", "un video de", "buscami", "buscame"
            ]
            import re
            for word in stopwords:
                # Reemplazar palabras completas usando límites de palabra (\b)
                query = re.sub(r'\b' + re.escape(word) + r'\b', '', query, flags=re.IGNORECASE).strip()
            
            # Limpiar marcadores de lista que puedan venir del Cerebro (-, *, números)
            query = re.sub(r'^[-*]\s*', '', query)
            query = re.sub(r'^\d+[\.\)]\s*', '', query)
            
            # Si después de limpiar no queda nada, usar la tarea original (fallo de seguridad)
            if not query:
                query = task

            if "youtube" in task or any(w in task for w in ["reproduc", "reprodiu", "repro", "ponme", "pon ", "canción", "cancion", "música", "musica"]):
                try:
                    print(f"[WebAgent] Buscando link directo para: {query}")
                    videosSearch = VideosSearch(query, limit = 1)
                    results = videosSearch.result()
                    
                    if results and results['result']:
                        video_url = results['result'][0]['link']
                        video_title = results['result'][0]['title']
                        webbrowser.open(video_url)
                        return f"Reproduciendo '{video_title}' en YouTube."
                except Exception as e:
                    print(f"[WebAgent] Error buscando video: {e}")
                
                # Fallback: Abrir búsqueda si falla lo anterior
                url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
                webbrowser.open(url)
                return f"Buscando '{query}' en YouTube para que lo escuches."
            else:
                url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
                webbrowser.open(url)
                return f"He buscado información actualizada sobre '{query}' en Google para ti."

        # Intentar extraer el sitio de la lista predefinida
        for name, url in self.sites.items():
            if name in task:
                webbrowser.open(url)
                return f"Entendido, abriendo {name} para ti."
        
        # Si no está en la lista, intentar buscar el patrón "abre [sitio].com"
        if "abre" in task:
            parts = task.split("abre")
            if len(parts) > 1:
                target = parts[1].strip().split(" ")[0]
                if "." not in target:
                    url = f"https://www.google.com/search?q={target}"
                    webbrowser.open(url)
                    return f"No estoy seguro del sitio exacto, pero he buscado {target} en Google."
                else:
                    url = f"https://{target}" if not target.startswith("http") else target
                    webbrowser.open(url)
                    return f"Abriendo {target}."
                    
        return "No pude identificar qué página quieres que abra."

web_agent = WebAgent()
