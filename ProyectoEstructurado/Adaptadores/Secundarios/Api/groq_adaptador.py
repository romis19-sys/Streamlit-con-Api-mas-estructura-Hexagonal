import json
import urllib.request
import urllib.error
from Dominio.puertos import ServicioIA
from Dominio.entidades import ResumenEnfermedad
from Configuracion.ajustes import CLAVE_API_GROQ

class GroqAdapter(ServicioIA):
    def __init__(self, clave_api: str = None):
        self._clave_api = clave_api or CLAVE_API_GROQ
        self._url = "https://api.groq.com/openai/v1/chat/completions"

    def generar_recomendacion(self, enfermedad: str, resumen: ResumenEnfermedad) -> str:
        if not self._clave_api:
            return "API de Groq no configurada."
        prompt = (
            f"Eres un experto en salud publica de Nicaragua. "
            f"Genera una recomendacion breve para {enfermedad} en Nicaragua. "
            f"Casos totales: {resumen.casos}, Recuperados: {resumen.recuperados}, "
            f"Fallecidos: {resumen.fallecidos}, Activos: {resumen.activos}. "
            f"Incluye medidas de prevencion y accion recomendadas."
        )
        return self._consultar_groq(prompt)

    def chat(self, enfermedad: str, mensaje: str, contexto: str) -> str:
        if not self._clave_api:
            return "API de Groq no configurada."
        prompt = (
            f"Eres un experto en salud publica de Nicaragua. "
            f"Contexto actual sobre {enfermedad}: {contexto}\n\n"
            f"Usuario: {mensaje}\nExperto:"
        )
        return self._consultar_groq(prompt)

    def _consultar_groq(self, prompt: str) -> str:
        payload = json.dumps({
            "model": "llama-3.1-8b-instant",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 300,
            "temperature": 0.7
        }).encode("utf-8")
        req = urllib.request.Request(
            self._url,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self._clave_api}"
            }
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            if e.code == 429:
                return "La cuota de la API de Groq se ha agotado. Intente mas tarde."
            return f"Error al consultar Groq: {e}"
        except Exception as e:
            return f"Error de conexion con Groq: {e}"
