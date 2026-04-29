from .base import Contrato


class ContratoNDA(Contrato):
    """
    Auditor especializado en acuerdos de confidencialidad (NDA).
    Valida contra el Código Civil y legislación de secretos empresariales.
    """

    def _get_tipo(self) -> str:
        return "Acuerdo de Confidencialidad (NDA)"

    def obtener_leyes_aplicables(self) -> list[str]:
        return [
            "Código Civil Español, Art. 1256: Validez del contrato",
            "Código Civil Español, Art. 1152-1155: Cláusulas penales",
            "Ley 1/2019 de Secretos Empresariales",
            "RGPD (Reglamento UE 2016/679): Si afecta a datos personales",
            "Directiva (UE) 2016/943: Protección de know-how",
        ]

    def obtener_prompt_especifico(self) -> str:
        return """
REGLAS ESPECÍFICAS PARA ACUERDOS DE CONFIDENCIALIDAD (NDA):

1. DURACIÓN PERPETUA: Si la obligación de confidencialidad es INDEFINIDA
   o PERPETUA es abusiva. Lo razonable es entre 2 y 5 años.

2. PENALIZACIONES EXCESIVAS: Multas superiores a 100.000€ sin justificación
   proporcional son desproporcionadas (Art. 1152 CC).

3. DEFINICIÓN DEMASIADO AMPLIA: Si define como confidencial "toda la
   información" sin excepciones (información pública, conocida previamente,
   desarrollada independientemente), es abusiva.

4. UNILATERALIDAD: Si solo una parte tiene obligaciones de confidencialidad
   en una relación bilateral, es desequilibrado.

5. NO COMPETENCIA SIN COMPENSACIÓN: Cláusulas de no competencia sin
   compensación económica pueden ser ilegales.

Marca como bandera roja cualquier cláusula desproporcionada o unilateral.
"""