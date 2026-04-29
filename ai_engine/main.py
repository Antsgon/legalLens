import os
import logging
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from schemas.models import AnalisisResultado, HealthResponse
from services.pdf_extractor import PDFExtractor
from contracts import ContratoAlquiler, ContratoNDA
from agents.legal_agent import LegalAgent

# ========== LOGGING ==========
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(name)s | %(levelname)s | %(message)s'
)
logger = logging.getLogger(__name__)

# ========== APLICACIÓN ==========
app = FastAPI(
    title="LegalLens - Motor IA",
    description="Microservicio de análisis inteligente de contratos legales",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# ========== CORS ==========
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ========== INSTANCIAS GLOBALES ==========
pdf_extractor = PDFExtractor()
agente_ia = LegalAgent()

# ========== FACTORY DE CONTRATOS ==========
CONTRATO_CLASSES = {
    'alquiler': ContratoAlquiler,
    'nda': ContratoNDA,
}


def crear_contrato(tipo: str, texto: str, cliente: str):
    """
    Factory Method: Decide qué clase instanciar según el tipo.

    Args:
        tipo: 'alquiler' o 'nda'
        texto: Texto extraído del PDF
        cliente: Nombre del cliente

    Returns:
        Instancia de ContratoAlquiler o ContratoNDA

    Raises:
        ValueError: Si el tipo no está soportado
    """
    clase = CONTRATO_CLASSES.get(tipo.lower())

    if clase is None:
        tipos_validos = ", ".join(CONTRATO_CLASSES.keys())
        raise ValueError(
            f"Tipo '{tipo}' no soportado. "
            f"Tipos válidos: {tipos_validos}"
        )

    logger.info(f"Instanciando {clase.__name__} para cliente '{cliente}'")
    return clase(texto=texto, cliente=cliente)


# ========== ENDPOINTS ==========

@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """
    Verifica que el servicio está activo.
    Django lo usa para saber si FastAPI está disponible.
    """
    return HealthResponse(
        status="online",
        service="LegalLens - Motor IA",
        version="1.0.0",
        llm_provider=f"{agente_ia.provider}/{agente_ia.model}"
    )


@app.post("/api/analizar", response_model=AnalisisResultado)
async def analizar_contrato(
    file: UploadFile = File(...),
    tipo_contrato: str = Form(...),
    cliente: str = Form(default="No especificado")
):
    """
    Endpoint principal. Recibe un PDF y devuelve el análisis completo.

    Flujo:
        1. Valida el archivo
        2. Extrae el texto del PDF
        3. Crea la clase de contrato correcta (Factory)
        4. Ejecuta la auditoría (Template Method + Agente IA)
        5. Devuelve el resultado estructurado

    Args:
        file: Archivo PDF del contrato
        tipo_contrato: 'alquiler' o 'nda'
        cliente: Nombre del cliente

    Returns:
        AnalisisResultado con entidades, puntos clave, alertas y riesgo
    """
    # 1. Validar que es un PDF
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Solo se aceptan archivos PDF."
        )

    try:
        # 2. Leer el archivo en memoria
        logger.info(
            f"Recibido: '{file.filename}' | "
            f"Tipo: {tipo_contrato} | "
            f"Cliente: {cliente}"
        )
        contenido = await file.read()

        if len(contenido) == 0:
            raise HTTPException(
                status_code=400,
                detail="El archivo PDF está vacío."
            )

        # 3. Extraer texto del PDF
        logger.info("Extrayendo texto del PDF...")
        texto = pdf_extractor.extraer_texto(contenido)

        # 4. Crear instancia de contrato (Factory Method)
        logger.info(f"Creando auditor para tipo: '{tipo_contrato}'")
        contrato = crear_contrato(tipo_contrato, texto, cliente)

        # 5. Ejecutar auditoría (Template Method + Agente IA)
        logger.info("Ejecutando auditoría con Agente IA...")
        resultado = contrato.ejecutar_auditoria(agente_ia)

        # 6. Construir y devolver respuesta validada por Pydantic
        return AnalisisResultado(
            texto_extraido=resultado.get('texto_extraido', texto),
            entidades=resultado.get('entidades', {}),
            puntos_clave=resultado.get('puntos_clave', []),
            banderas_rojas=resultado.get('banderas_rojas', []),
            riesgo_total=resultado.get('riesgo_total', 'Sin evaluar')
        )

    except ValueError as e:
        logger.error(f"Error de validación: {e}")
        raise HTTPException(status_code=400, detail=str(e))

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f"Error inesperado: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error interno: {str(e)}"
        )


# ========== EVENTOS ==========

@app.on_event("startup")
async def startup_event():
    """Se ejecuta cuando FastAPI arranca."""
    logger.info("=" * 50)
    logger.info("LegalLens - Motor IA iniciado")
    logger.info(f"Proveedor LLM: {agente_ia.provider}/{agente_ia.model}")
    logger.info(f"Contratos soportados: {list(CONTRATO_CLASSES.keys())}")
    logger.info("=" * 50)