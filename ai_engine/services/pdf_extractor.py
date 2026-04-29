import io
import logging
from PyPDF2 import PdfReader

logger = logging.getLogger(__name__)


class PDFExtractor:
    """
    Extrae texto de archivos PDF usando PyPDF2.
    Recibe bytes y devuelve el texto completo del documento.
    """

    @staticmethod
    def extraer_texto(contenido_bytes: bytes) -> str:
        """
        Extrae el texto completo de un PDF.

        Args:
            contenido_bytes: Contenido del archivo PDF en bytes.

        Returns:
            Texto extraído como string.
        """
        try:
            reader = PdfReader(io.BytesIO(contenido_bytes))
            texto_completo = []

            for i, page in enumerate(reader.pages):
                texto_pagina = page.extract_text()
                if texto_pagina:
                    texto_completo.append(
                        f"--- Página {i + 1} ---\n{texto_pagina}"
                    )

            texto_final = "\n\n".join(texto_completo)

            if not texto_final.strip():
                logger.warning("PDF sin texto extraíble (puede ser escaneado)")
                return "No se pudo extraer texto. El PDF puede ser una imagen escaneada."

            logger.info(
                f"Texto extraído: {len(texto_final)} caracteres "
                f"de {len(reader.pages)} páginas"
            )
            return texto_final

        except Exception as e:
            logger.error(f"Error al extraer texto del PDF: {e}")
            raise ValueError(f"Error al procesar el PDF: {str(e)}")