from django.contrib import admin
from django.db.models import Count, Q
from django.utils.html import format_html
from .models import Contrato


@admin.register(Contrato)
class ContratoAdmin(admin.ModelAdmin):

    list_display = [
        'nombre_archivo',
        'cliente',
        'tipo_badge',
        'usuario',
        'estado_badge',
        'num_alertas_display',
        'riesgo_display',
        'fecha_subida',
    ]

    list_filter = ['estado', 'tipo', 'fecha_subida', 'usuario']

    search_fields = ['nombre_archivo', 'cliente', 'usuario__username']

    readonly_fields = [
        'nombre_archivo', 'texto_extraido', 'resultado_json',
        'fecha_subida', 'fecha_analisis'
    ]

    list_per_page = 25

    date_hierarchy = 'fecha_subida'

    # ===== Columnas personalizadas =====

    def tipo_badge(self, obj):
        colors = {
            'alquiler': '#3B82F6',
            'nda': '#8B5CF6',
        }
        color = colors.get(obj.tipo, '#6B7280')
        return format_html(
            '<span style="background:{}; color:white; padding:3px 10px; '
            'border-radius:12px; font-size:11px; font-weight:600;">{}</span>',
            color, obj.get_tipo_display()
        )
    tipo_badge.short_description = 'Tipo'

    def estado_badge(self, obj):
        colors = {
            'pendiente': '#F59E0B',
            'procesando': '#3B82F6',
            'limpio': '#10B981',
            'alerta': '#EF4444',
            'error': '#6B7280',
        }
        color = colors.get(obj.estado, '#6B7280')
        return format_html(
            '<span style="background:{}; color:white; padding:3px 10px; '
            'border-radius:12px; font-size:11px; font-weight:600;">{}</span>',
            color, obj.get_estado_display()
        )
    estado_badge.short_description = 'Estado'

    def num_alertas_display(self, obj):
        n = obj.num_alertas
        if n > 0:
            return format_html(
                '<span style="color:#EF4444; font-weight:bold;">🚩 {}</span>', n
            )
        return format_html('<span style="color:#10B981;">✓ 0</span>')
    num_alertas_display.short_description = 'Alertas'

    def riesgo_display(self, obj):
        riesgo = obj.riesgo
        colors = {
            'Bajo': '#10B981',
            'Medio': '#F59E0B',
            'Alto': '#F97316',
            'Crítico': '#EF4444',
        }
        color = colors.get(riesgo, '#6B7280')
        return format_html(
            '<span style="color:{}; font-weight:bold;">{}</span>',
            color, riesgo
        )
    riesgo_display.short_description = 'Riesgo'

    # ===== Estadísticas globales =====

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}

        queryset = Contrato.objects.all()
        stats = queryset.aggregate(
            total=Count('id'),
            limpios=Count('id', filter=Q(estado='limpio')),
            con_alertas=Count('id', filter=Q(estado='alerta')),
            pendientes=Count('id', filter=Q(estado__in=['pendiente', 'procesando'])),
            errores=Count('id', filter=Q(estado='error')),
            alquileres=Count('id', filter=Q(tipo='alquiler')),
            ndas=Count('id', filter=Q(tipo='nda')),
        )
        extra_context['stats'] = stats

        return super().changelist_view(request, extra_context=extra_context)


# Personalizar títulos del admin
admin.site.site_header = '⚖️ LegalLens - Panel de Administración'
admin.site.site_title = 'LegalLens Admin'
admin.site.index_title = 'Gestión del Sistema de Auditoría Legal'