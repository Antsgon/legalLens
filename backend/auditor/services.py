import requests
import logging
from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)


def verificar_conexion_fastapi() -> dict:
    """
    Comprueba que el servicio FastAPI está disponible.
    La vista health_check_view de Django llama a este método.

    Returns:
        Diccionario con el estado del servicio.
    """
    try:
        response = requests.get(
            f"{settings.FASTAPI_URL}/api/health",
            timeout=5
        )
        return response.json()

    except requests.ConnectionError:
        logger.error("No se pudo conectar con FastAPI.")
        return {
            "status": "offline",
            "message": "Servicio no disponible"
        }

    except requests.Timeout:
        logger.error("Timeout al conectar con FastAPI.")
        return {
            "status": "timeout",
            "message": "El servicio tardó demasiado en responder"
        }

    except Exception as e:
        logger.error(f"Error inesperado al verificar FastAPI: {e}")
        return {
            "status": "error",
            "message": str(e)
        }


def enviar_contrato_a_fastapi(contrato) -> dict:
    """
    Envía un contrato PDF al microservicio FastAPI para su análisis.

    Flujo interno:
        1. Marca el contrato como 'procesando'
        2. Abre el PDF y lo envía a FastAPI
        3. Recibe el resultado JSON
        4. Actualiza el contrato en la BD
        5. Devuelve el resultado

    Args:
        contrato: Instancia del modelo Contrato de Django.

    Returns:
        Diccionario con el resultado del análisis.
        Si hay error, contiene la clave 'error'.
    """

    # 1. Marcar como procesando
    contrato.estado = 'procesando'
    contrato.save(update_fields=['estado'])
    logger.info(
        f"Iniciando análisis: '{contrato.nombre_archivo}' "
        f"(tipo: {contrato.tipo})"
    )

    try:
        # 2. Abrir el PDF y preparar la petición
        with contrato.archivo_pdf.open('rb') as pdf_file:

            files = {
                'file': (
                    contrato.nombre_archivo,
                    pdf_file,
                    'application/pdf'
                )
            }
            data = {
                'tipo_contrato': contrato.tipo,
                'cliente': contrato.cliente
            }

            # 3. Enviar a FastAPI
            logger.info(
                f"Enviando a FastAPI: {settings.FASTAPI_URL}/api/analizar"
            )
            response = requests.post(
                f"{settings.FASTAPI_URL}/api/analizar",
                files=files,
                data=data,
                timeout=120
            )

        # 4. Procesar respuesta exitosa
        if response.status_code == 200:
            resultado = response.json()
            logger.info("Respuesta recibida de FastAPI correctamente.")

            # Actualizar el contrato con los resultados
            contrato.resultado_json = resultado
            contrato.texto_extraido = resultado.get('texto_extraido', '')
            contrato.fecha_analisis = timezone.now()

            # Determinar el estado según si hay alertas
            banderas = resultado.get('banderas_rojas', [])
            contrato.estado = 'alerta' if banderas else 'limpio'

            contrato.save()

            logger.info(
                f"Análisis guardado: estado='{contrato.estado}', "
                f"alertas={len(banderas)}"
            )
            return resultado

        # 5. Manejar error de FastAPI
        else:
            try:
                error_detail = response.json().get('detail', 'Error desconocido')
            except Exception:
                error_detail = f"HTTP {response.status_code}"

            logger.error(
                f"FastAPI respondió con error "
                f"{response.status_code}: {error_detail}"
            )
            return _guardar_error(contrato, error_detail)

    except requests.ConnectionError:
        mensaje = (
            "No se pudo conectar con el servicio de IA. "
            "Comprueba que está activo."
        )
        logger.error(mensaje)
        return _guardar_error(contrato, mensaje)

    except requests.Timeout:
        mensaje = (
            "El análisis tardó demasiado. "
            "Inténtalo de nuevo con un documento más corto."
        )
        logger.error("Timeout al esperar respuesta de FastAPI.")
        return _guardar_error(contrato, mensaje)

    except Exception as e:
        mensaje = f"Error inesperado: {str(e)}"
        logger.error(f"Error en enviar_contrato_a_fastapi: {e}", exc_info=True)
        return _guardar_error(contrato, mensaje)


def _guardar_error(contrato, mensaje: str) -> dict:
    """
    Función auxiliar privada.
    Guarda el estado de error en el contrato y devuelve el dict de error.

    Args:
        contrato: Instancia del modelo Contrato.
        mensaje: Descripción del error ocurrido.

    Returns:
        Diccionario con la clave 'error' y el mensaje.
    """
    contrato.estado = 'error'
    contrato.resultado_json = {'error': mensaje}
    contrato.fecha_analisis = timezone.now()
    contrato.save()
    return {'error': mensaje}