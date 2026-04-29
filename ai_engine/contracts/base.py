from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)


class Contrato(ABC):
    """
    Clase abstracta base para todos los tipos de contrato.
    Implementa el Patrón Template Method.

    Define el ESQUELETO del algoritmo de auditoría.
    Las subclases implementan los pasos específicos.
    """

    def __init__(self, texto: str, cliente: str = ""):
        self.texto = texto
        self.cliente = cliente
        self.tipo = self._get_tipo()

    @abstractmethod
    def _get_tipo(self) -> str:
        """Retorna el identificador del tipo de contrato."""
        pass

    @abstractmethod
    def obtener_prompt_especifico(self) -> str:
        """
        Cada subclase define qué reglas legales verificar.
        Este es el paso que varía entre tipos de contrato.
        """
        pass

    @abstractmethod
    def obtener_leyes_aplicables(self) -> list[str]:
        """Retorna las leyes relevantes para este contrato."""
        pass

    def construir_prompt_completo(self) -> str:
        """
        Template Method: Construye el prompt combinando
        la estructura común con las reglas específicas.
        Este método NO es abstracto: es el algoritmo común.
        """
        leyes = "\n".join(
            f"  - {ley}" for ley in self.obtener_leyes_aplicables()
        )
        prompt_especifico = self.obtener_prompt_especifico()

        prompt = f"""Eres un auditor legal experto en derecho español.
Analiza el siguiente contrato y genera un informe estructurado.

TIPO DE CONTRATO: {self.tipo}
CLIENTE: {self.cliente}

LEGISLACIÓN APLICABLE:
{leyes}

INSTRUCCIONES ESPECÍFICAS:
{prompt_especifico}

INSTRUCCIONES GENERALES:
1. Extrae las ENTIDADES CLAVE (firmantes, DNI/NIF, fechas, importes, duración).
2. Identifica los PUNTOS CLAVE del contrato (máximo 5).
3. Detecta CLÁUSULAS ABUSIVAS o ILEGALES. Sé específico: indica qué
   cláusula es problemática, por qué es ilegal y qué ley incumple.
4. Evalúa el RIESGO TOTAL: Bajo, Medio, Alto o Crítico.

FORMATO DE RESPUESTA (responde SOLO con este JSON, sin texto adicional):
{{
    "entidades": {{
        "firmante_1": "nombre",
        "firmante_2": "nombre",
        "dni_nif": "valor",
        "fecha_firma": "fecha",
        "duracion": "periodo",
        "importe": "cantidad"
    }},
    "puntos_clave": [
        "Punto 1",
        "Punto 2"
    ],
    "banderas_rojas": [
        "Descripción detallada de la cláusula abusiva"
    ],
    "riesgo_total": "Bajo|Medio|Alto|Crítico"
}}

CONTRATO A ANALIZAR:
\"\"\"
{self.texto[:8000]}
\"\"\"
"""
        logger.info(
            f"Prompt construido para '{self.tipo}' ({len(prompt)} chars)"
        )
        return prompt

    def ejecutar_auditoria(self, agente_ia) -> dict:
        """
        Orquesta el flujo completo de auditoría.
        Este es el Template Method principal.

        1. Construye el prompt (delega en subclases)
        2. Llama al agente IA
        3. Añade el texto extraído al resultado
        """
        logger.info(f"Iniciando auditoría tipo '{self.tipo}'")

        prompt = self.construir_prompt_completo()
        resultado = agente_ia.analizar(prompt)
        resultado['texto_extraido'] = self.texto

        logger.info(f"Auditoría completada. Riesgo: {resultado.get('riesgo_total')}")
        return resultado