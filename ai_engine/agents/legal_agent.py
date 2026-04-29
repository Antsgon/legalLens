import os
import json
import logging
import re
from openai import OpenAI

logger = logging.getLogger(__name__)


class LegalAgent:
    """
    Agente de IA especializado en auditoría legal.

    Responsabilidades:
        - Configurar la conexión con el LLM (OpenAI u Ollama)
        - Enviar prompts y recibir respuestas
        - Parsear el JSON de respuesta
        - Manejar errores de comunicación

    NO conoce las reglas legales. Eso es trabajo de las clases Contrato.
    Solo sabe hablar con la IA y estructurar la respuesta.
    """

    def __init__(self):
        self.provider = os.getenv('LLM_PROVIDER', 'openai').lower()
        self.client = None
        self.model = None
        self._configurar_cliente()

    def _configurar_cliente(self):
        """Configura el cliente según el proveedor del .env."""
        if self.provider == 'ollama':
            self._configurar_ollama()
        elif self.provider == 'gemini':
            self._configurar_gemini()  # ← NUEVO
        elif self.provider == 'openai':
            self._configurar_openai()
        else:
            logger.warning(
                f"Proveedor '{self.provider}' no reconocido. "
                f"Usando modo simulación."
            )
            self.model = 'simulacion'

    def _configurar_gemini(self):
        """
        Configura Google Gemini usando la API compatible con OpenAI.
        Así no necesitamos cambiar el código, solo la URL.
        """
        api_key = os.getenv('GEMINI_API_KEY', '')

        if not api_key:
            logger.warning("GEMINI_API_KEY no configurada. Modo simulación.")
            self.model = 'simulacion'
            return

        self.client = OpenAI(
            base_url="https://generativelanguage.googleapis.com/v1beta/openai",
            api_key=api_key
        )
        # El modelo que mencionaste: gemini-2.5-flash-lite (o gemini-1.5-flash)
        self.model = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash-lite')
        logger.info(f"Cliente Gemini configurado (modelo: {self.model})")

    def _configurar_openai(self):
        """Configura el cliente de OpenAI."""
        api_key = os.getenv('OPENAI_API_KEY', '')

        if not api_key or 'tu-clave' in api_key:
            logger.warning(
                "OPENAI_API_KEY no configurada. "
                "El sistema funcionará en modo simulación."
            )
            self.model = 'simulacion'
            return

        self.client = OpenAI(api_key=api_key)
        self.model = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')
        logger.info(f"Cliente OpenAI configurado (modelo: {self.model})")

    # def _configurar_ollama(self):
    #     """
    #     Configura Ollama usando la misma interfaz de OpenAI.
    #     Ollama implementa la API compatible con OpenAI.
    #     """
    #     ollama_url = os.getenv(
    #         'OLLAMA_BASE_URL',
    #         'http://host.docker.internal:11434'
    #     )
    #     self.client = OpenAI(
    #         base_url=f"{ollama_url}/v1",
    #         api_key="ollama"
    #     )
    #     self.model = os.getenv('OLLAMA_MODEL', 'llama3.1')
    #     logger.info(
    #         f"Cliente Ollama configurado "
    #         f"(url: {ollama_url}, modelo: {self.model})"
    #     )

    def analizar(self, prompt: str) -> dict:
        """
        Método principal. Envía el prompt al LLM y retorna el resultado.

        Args:
            prompt: Prompt completo construido por la clase Contrato.

        Returns:
            Diccionario con entidades, puntos_clave, banderas_rojas y riesgo_total.
        """
        if self.client is None:
            logger.info("Modo simulación activo.")
            return self._respuesta_simulada()

        try:
            logger.info(
                f"Enviando análisis al LLM "
                f"({self.provider}/{self.model})..."
            )

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Eres un auditor legal experto en derecho español. "
                            "SIEMPRE respondes en formato JSON válido y puro, "
                            "sin bloques de código markdown, sin texto adicional. "
                            "Solo el objeto JSON."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,
                max_tokens=4000,
            )

            respuesta_texto = response.choices[0].message.content.strip()
            logger.info(
                f"Respuesta recibida ({len(respuesta_texto)} chars)"
            )

            return self._parsear_respuesta(respuesta_texto)

        except Exception as e:
            logger.error(f"Error al comunicarse con el LLM: {e}")
            return self._respuesta_error(str(e))

    def _parsear_respuesta(self, texto: str) -> dict:
        """
        Parsea la respuesta del LLM a un diccionario Python.

        El LLM a veces devuelve el JSON dentro de bloques markdown
        o con texto adicional. Este método lo maneja.

        Args:
            texto: Texto crudo de respuesta del LLM.

        Returns:
            Diccionario con los datos del análisis.
        """
        # Intento 1: Parseo directo (caso ideal)
        try:
            return json.loads(texto)
        except json.JSONDecodeError:
            pass

        # Intento 2: Extraer de bloque markdown ```json ... ```
        json_match = re.search(
            r'```(?:json)?\s*(\{.*?\})\s*```',
            texto,
            re.DOTALL
        )
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except json.JSONDecodeError:
                pass

        # Intento 3: Buscar cualquier objeto JSON en el texto
        json_match = re.search(
            r'\{.*\}',
            texto,
            re.DOTALL
        )
        if json_match:
            try:
                return json.loads(json_match.group(0))
            except json.JSONDecodeError:
                pass

        # Si nada funciona: devolver la respuesta como texto plano
        logger.warning(
            "No se pudo parsear la respuesta como JSON. "
            "Devolviendo como texto."
        )
        return {
            "entidades": {},
            "puntos_clave": [texto[:500]],
            "banderas_rojas": [],
            "riesgo_total": "Sin evaluar"
        }

    def _respuesta_error(self, mensaje_error: str) -> dict:
        """Respuesta estándar cuando hay un error de comunicación."""
        return {
            "entidades": {},
            "puntos_clave": ["Error al analizar el contrato"],
            "banderas_rojas": [
                f"Error del sistema de IA: {mensaje_error}"
            ],
            "riesgo_total": "Sin evaluar"
        }

    def _respuesta_simulada(self) -> dict:
        """
        Respuesta de ejemplo para desarrollo sin API key.
        Permite probar toda la interfaz sin gastar tokens.
        """
        return {
            "entidades": {
                "firmante_1": "Juan García López (Arrendador)",
                "firmante_2": "María Pérez Rodríguez (Arrendataria)",
                "dni_arrendador": "12345678A",
                "dni_arrendataria": "87654321B",
                "fecha_firma": "15 de enero de 2024",
                "duracion": "3 años",
                "importe_renta": "850€/mes"
            },
            "puntos_clave": [
                "Contrato de arrendamiento de vivienda habitual",
                "Duración pactada: 3 años con prórroga anual",
                "Renta mensual: 850€ actualizable según IPC",
                "Fianza: 3 meses (ILEGAL según Art. 36 LAU)",
                "⚠️ MODO SIMULACIÓN: Configure OPENAI_API_KEY para análisis real"
            ],
            "banderas_rojas": [
                "FIANZA ILEGAL: Se exigen 3 meses de fianza (2.550€). "
                "El Art. 36 de la LAU establece un máximo de 1 mensualidad "
                "para arrendamiento de vivienda. Exceso: 1.700€.",
                "REPARACIONES ILEGALES: La cláusula 5ª obliga al inquilino "
                "a pagar reparaciones de fontanería y calefacción. "
                "El Art. 21 LAU establece que estas son responsabilidad "
                "del arrendador.",
                "⚙️ MODO DEMO: Configure OPENAI_API_KEY en .env "
                "para obtener un análisis real con inteligencia artificial."
            ],
            "riesgo_total": "Alto"
        }