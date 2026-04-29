from django.db import models
from django.contrib.auth.models import User


class TipoContrato(models.TextChoices):
    ALQUILER = 'alquiler', 'Contrato de Alquiler'
    NDA = 'nda', 'Acuerdo de Confidencialidad (NDA)'


class EstadoContrato(models.TextChoices):
    PENDIENTE = 'pendiente', 'Pendiente de análisis'
    PROCESANDO = 'procesando', 'Procesando...'
    LIMPIO = 'limpio', 'Limpio - Sin alertas'
    ALERTA = 'alerta', 'Con Banderas Rojas'
    ERROR = 'error', 'Error en el análisis'


class Contrato(models.Model):
    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='contratos',
        verbose_name='Abogado'
    )
    nombre_archivo = models.CharField(max_length=255, verbose_name='Nombre del archivo')
    cliente = models.CharField(max_length=255, verbose_name='Nombre del cliente')
    tipo = models.CharField(
        max_length=20,
        choices=TipoContrato.choices,
        verbose_name='Tipo de contrato'
    )
    archivo_pdf = models.FileField(
        upload_to='contratos/%Y/%m/',
        verbose_name='Archivo PDF'
    )
    estado = models.CharField(
        max_length=20,
        choices=EstadoContrato.choices,
        default=EstadoContrato.PENDIENTE,
        verbose_name='Estado'
    )
    texto_extraido = models.TextField(blank=True, default='', verbose_name='Texto extraído')
    resultado_json = models.JSONField(
        null=True,
        blank=True,
        verbose_name='Resultado del análisis'
    )
    fecha_subida = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de subida')
    fecha_analisis = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de análisis'
    )

    class Meta:
        verbose_name = 'Contrato'
        verbose_name_plural = 'Contratos'
        ordering = ['-fecha_subida']

    def __str__(self):
        return f"{self.nombre_archivo} - {self.cliente}"

    @property
    def tiene_alertas(self):
        if self.resultado_json and 'banderas_rojas' in self.resultado_json:
            return len(self.resultado_json['banderas_rojas']) > 0
        return False

    @property
    def num_alertas(self):
        if self.resultado_json and 'banderas_rojas' in self.resultado_json:
            return len(self.resultado_json['banderas_rojas'])
        return 0

    @property
    def riesgo(self):
        if self.resultado_json and 'riesgo_total' in self.resultado_json:
            return self.resultado_json['riesgo_total']
        return 'Sin evaluar'