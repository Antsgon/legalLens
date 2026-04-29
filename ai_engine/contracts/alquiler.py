from .base import Contrato


class ContratoAlquiler(Contrato):
    """
    Auditor especializado en contratos de alquiler.
    Valida contra la Ley de Arrendamientos Urbanos (LAU).
    """

    def _get_tipo(self) -> str:
        return "Contrato de Alquiler de Vivienda"

    def obtener_leyes_aplicables(self) -> list[str]:
        return [
            "Ley 29/1994 de Arrendamientos Urbanos (LAU)",
            "Art. 36 LAU: Fianza máxima de UNA mensualidad en vivienda",
            "Art. 21 LAU: Reparaciones de conservación a cargo del arrendador",
            "Art. 9 LAU: Duración mínima 5 años (7 si arrendador es persona jurídica)",
            "Art. 20 LAU: Gastos de gestión inmobiliaria a cargo del arrendador",
        ]

    def obtener_prompt_especifico(self) -> str:
        return """
REGLAS ESPECÍFICAS PARA CONTRATOS DE ALQUILER:

1. FIANZA ILEGAL: Si pide más de 1 mes de renta como fianza es ILEGAL (Art. 36 LAU).
   Las garantías adicionales no pueden superar 2 mensualidades.

2. REPARACIONES: El inquilino NO debe pagar reparaciones estructurales
   (fontanería, electricidad, tejado). Solo las del mal uso son suyas (Art. 21 LAU).

3. DURACIÓN ABUSIVA: Si establece menos de 5 años sin derecho a prórroga
   obligatoria, vulnera el Art. 9 LAU.

4. GASTOS ILEGALES: Si el arrendador es empresa y obliga al inquilino
   a pagar honorarios de inmobiliaria, es ilegal (Art. 20 LAU).

5. ACTUALIZACIÓN DE RENTA: Subidas superiores al índice legal son abusivas.

Marca como bandera roja cualquier cláusula que contradiga la LAU.
"""