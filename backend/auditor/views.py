from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .services import enviar_contrato_a_fastapi, verificar_conexion_fastapi
from .models import Contrato
from .forms import RegistroForm, ContratoUploadForm


# ========== REGISTRO ==========

def registro_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'¡Bienvenido/a, {user.first_name}!')
            return redirect('dashboard')
    else:
        form = RegistroForm()

    return render(request, 'registration/register.html', {'form': form})


# ========== DASHBOARD ==========

@login_required
def dashboard_view(request):
    contratos = Contrato.objects.filter(usuario=request.user)

    total = contratos.count()
    limpios = contratos.filter(estado='limpio').count()
    alertas = contratos.filter(estado='alerta').count()
    pendientes = contratos.filter(estado__in=['pendiente', 'procesando']).count()

    context = {
        'contratos': contratos,
        'stats': {
            'total': total,
            'limpios': limpios,
            'alertas': alertas,
            'pendientes': pendientes,
        }
    }
    return render(request, 'auditor/dashboard.html', context)


# ========== SUBIR CONTRATO ==========

@login_required
def upload_view(request):
    if request.method == 'POST':
        form = ContratoUploadForm(request.POST, request.FILES)
        if form.is_valid():
            contrato = form.save(commit=False)
            contrato.usuario = request.user
            contrato.nombre_archivo = request.FILES['archivo_pdf'].name
            contrato.save()

            messages.info(
                request,
                'Contrato subido. Iniciando análisis con IA...'
            )

            # ← ESTA ES LA LÍNEA QUE FALTABA
            resultado = enviar_contrato_a_fastapi(contrato)

            if 'error' in resultado:
                messages.error(
                    request,
                    f'Error en el análisis: {resultado["error"]}'
                )
            else:
                if contrato.estado == 'alerta':
                    messages.warning(
                        request,
                        f'⚠️ Se encontraron '
                        f'{contrato.num_alertas} alertas en el contrato.'
                    )
                else:
                    messages.success(
                        request,
                        '✅ Contrato analizado sin problemas.'
                    )

            return redirect('report', pk=contrato.pk)
    else:
        form = ContratoUploadForm()

    return render(request, 'auditor/upload.html', {'form': form})


# ========== INFORME ==========

@login_required
def report_view(request, pk):
    contrato = get_object_or_404(Contrato, pk=pk, usuario=request.user)

    resultado = contrato.resultado_json or {}
    datos_clave = resultado.get('puntos_clave', [])
    banderas_rojas = resultado.get('banderas_rojas', [])
    riesgo = resultado.get('riesgo_total', 'Sin evaluar')
    entidades = resultado.get('entidades', {})

    context = {
        'contrato': contrato,
        'datos_clave': datos_clave,
        'banderas_rojas': banderas_rojas,
        'riesgo': riesgo,
        'entidades': entidades,
    }
    return render(request, 'auditor/report.html', context)


# ========== HEALTH CHECK ==========

@login_required
def health_check_view(request):
    estado = verificar_conexion_fastapi()
    return JsonResponse(estado)